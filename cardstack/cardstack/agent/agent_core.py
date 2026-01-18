import os
import google.generativeai as genai
from typing import List, Dict, Any, Optional
from cardstack.core.database import SessionLocal
from cardstack.services.card_service import CardService
from cardstack.services.transaction_service import TransactionService
from cardstack.services.optimization_service import OptimizationService
from cardstack.services.milestone_service import MilestoneService
from cardstack.core.config import config
from dotenv import load_dotenv

load_dotenv()

class CardStackAgent:
    def __init__(self):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment")
        
        genai.configure(api_key=api_key)
        
        # Define the tools (functions) the model can call
        self.tools = [
            self.add_card_tool,
            self.remove_card_tool,
            self.add_transaction_tool,
            self.get_optimization_advice_tool
        ]
        
        self.model = genai.GenerativeModel(
            model_name=config.get("agent.model", "gemini-1.5-pro"),
            generation_config={"temperature": config.get("agent.temperature", 0.1)},
            tools=self.tools
        )
        self.chat_session = self.model.start_chat(enable_automatic_function_calling=True)

    def _get_context(self) -> str:
        db = SessionLocal()
        card_service = CardService(db)
        trans_service = TransactionService(db)
        m_service = MilestoneService(db)
        
        cards = card_service.list_cards()
        spending = trans_service.get_spending_by_category()
        
        context = "User's Credit Cards & Milestones:\n"
        for c in cards:
            context += f"- {c.name} ({c.issuer}): {c.base_reward_rate}% base reward.\n"
            m_progress = m_service.get_milestone_progress(c.id)
            if m_progress:
                for p in m_progress:
                    m = p["milestone"]
                    context += f"  * Milestone: {m.reward_description} (Target: ₹{m.threshold_amount:,.2f})\n"
                    context += f"    Progress: ₹{p['current_spend']:,.2f} spent, ₹{p['remaining']:,.2f} remaining ({p['progress_pct']:.1f}% done)\n"
        
        context += "\nRecent Spending by Category:\n"
        for cat, amt in spending.items():
            context += f"- {cat}: ₹{amt:,.2f}\n"
            
        db.close()
        return context

    # --- Tool Definitions ---

    def add_card_tool(self, name: str, issuer: str, credit_limit: float, base_reward_rate: float) -> str:
        """
        Adds a new credit card to the user's portfolio.
        Args:
            name: Name of the card (e.g., 'Axis Atlas')
            issuer: Name of the bank (e.g., 'Axis Bank')
            credit_limit: The total credit limit in Rupees
            base_reward_rate: The base reward percentage (e.g., 2.0 for 2%)
        """
        db = SessionLocal()
        try:
            service = CardService(db)
            card = service.add_card(name, issuer, credit_limit, base_reward_rate)
            return f"Successfully added card: {card.name} with a limit of ₹{card.credit_limit:,.2f}."
        except Exception as e:
            return f"Error adding card: {str(e)}"
        finally:
            db.close()

    def remove_card_tool(self, card_name: str) -> str:
        """
        Removes a credit card from the user's portfolio by name.
        """
        db = SessionLocal()
        try:
            service = CardService(db)
            cards = service.list_cards()
            card = next((c for c in cards if c.name.lower() == card_name.lower()), None)
            if not card:
                return f"Card '{card_name}' not found in portfolio."
            service.remove_card(card.id)
            return f"Successfully removed card: {card.name}."
        except Exception as e:
            return f"Error removing card: {str(e)}"
        finally:
            db.close()

    def add_transaction_tool(self, card_name: str, merchant: str, amount: float, category: str) -> str:
        """
        Adds a single transaction for a specific card.
        Args:
            card_name: Name of the card used for the purchase
            merchant: Name of the store or service
            amount: Amount spent in Rupees
            category: Spending category (e.g., 'Dining', 'Travel', 'Shopping')
        """
        db = SessionLocal()
        try:
            card_service = CardService(db)
            card = next((c for c in card_service.list_cards() if c.name.lower() == card_name.lower()), None)
            if not card:
                return f"Card '{card_name}' not found."
            
            trans_service = TransactionService(db)
            trans_service.add_transaction(card.id, datetime.now(), merchant, amount, category)
            return f"Recorded transaction: ₹{amount:,.2f} at {merchant} on {card.name}."
        except Exception as e:
            return f"Error adding transaction: {str(e)}"
        finally:
            db.close()

    def get_optimization_advice_tool(self, amount: float, category: str) -> str:
        """
        Calculates the best card to use for a specific purchase amount and category.
        """
        db = SessionLocal()
        try:
            service = OptimizationService(db)
            rec = service.recommend_card(amount, category)
            if not rec:
                return "No suitable card found for this purchase."
            return f"Recommended Card: {rec.card_name}\nReasoning: {rec.reasoning}\nEffective Rate: {rec.effective_rate}%"
        finally:
            db.close()

    def chat_query(self, query: str) -> str:
        context = self._get_context()
        
        prompt = f"""
        You are a credit card optimization assistant for CardStack.
        Your goal is to help the user maximize their rewards and manage their credit cards effectively.
        
        Current System State:
        {context}
        
        Capabilities:
        - You can add or remove cards via your tools.
        - You can record transactions manually.
        - You can provide optimization advice for specific purchases.
        - If the user mentions PDFs or images, let them know they can use the 'Upload' button in the dashboard.
        
        Guidelines:
        - Always double check card names before removing.
        - Be concise and professional.
        - When adding a card, confirm the limit and rate.
        
        User Query: {query}
        """
        
        response = self.chat_session.send_message(prompt)
        return response.text

    def analyze_spending(self) -> str:
        context = self._get_context()
        prompt = f"Analyze patterns and suggest optimization: {context}"
        response = self.model.generate_content(prompt)
        return response.text
