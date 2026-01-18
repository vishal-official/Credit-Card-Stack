import os
import shutil
from pathlib import Path
from cardstack.core.database import init_db, SessionLocal
from cardstack.services.card_service import CardService
from cardstack.services.transaction_service import TransactionService
from cardstack.services.family_service import FamilyService
from cardstack.services.milestone_service import MilestoneService
from cardstack.services.optimization_service import OptimizationService
from cardstack.core.models import Card, Member, Transaction
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table

console = Console()

def run_real_world_preview():
    # Target the main database for the web server
    db_path = Path("cardstack.db").absolute()
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    
    console.rule("[bold cyan]CardStack Real-World Portfolio Preview[/bold cyan]")
    
    init_db()
    db = SessionLocal()
    
    # Clean up existing data to avoid duplicates
    from cardstack.core.models import Milestone, Transaction, RewardCategory, Card, Member
    db.query(Milestone).delete()
    db.query(Transaction).delete()
    db.query(RewardCategory).delete()
    db.query(Card).delete()
    db.query(Member).delete()
    db.commit()
    
    # Initialization
    card_service = CardService(db)
    trans_service = TransactionService(db)
    family_service = FamilyService(db)
    m_service = MilestoneService(db)
    opt_service = OptimizationService(db)
    
    # 2. Add Family Members
    user = family_service.add_member("User", "Primary")
    wife = family_service.add_member("Wife", "Spouse")
    
    # 3. Add Existing Cards
    # ICICI Emeralde Private Metal
    emeralde = card_service.add_card(
        name="ICICI Emeralde Private Metal", 
        issuer="ICICI", 
        card_type="Visa Infinite", 
        base_reward_rate=3.0,
        member_id=user.id
    )
    # Milestone for Fee Waiver (10L)
    m_service.add_milestone(
        emeralde.id,
        threshold_amount=1000000.0,
        reward_description="Annual Fee Waiver (₹10L Spend Target)",
        period_type="annual",
        period_start=datetime.now() - timedelta(days=30),
        period_end=datetime.now() + timedelta(days=335)
    )
    
    # Amazon Pay ICICI
    amazon_pay = card_service.add_card(
        name="Amazon Pay ICICI", 
        issuer="ICICI", 
        card_type="Visa Signature", 
        base_reward_rate=1.0,
        member_id=user.id
    )
    card_service.add_reward_category(amazon_pay.id, "Shopping", 5.0)
    # Milestone for Welcome/Monthly Offer
    m_service.add_milestone(
        amazon_pay.id,
        threshold_amount=100000.0,
        reward_description="₹1,000 Milestone Voucher",
        period_type="quarterly",
        period_start=datetime.now() - timedelta(days=30),
        period_end=datetime.now() + timedelta(days=60)
    )
    
    # Add-on for wife
    emeralde_addon = card_service.add_card(
        name="ICICI Emeralde Private (Add-on)", 
        issuer="ICICI", 
        card_type="Visa Infinite", 
        base_reward_rate=3.0,
        member_id=wife.id
    )
    
    # 4. Add Prospective Cards
    hsbc_travel = card_service.add_card(
        name="HSBC Travel One", 
        issuer="HSBC", 
        card_type="MasterCard", 
        base_reward_rate=1.5,
        member_id=user.id
    )
    card_service.add_reward_category(hsbc_travel.id, "Travel", 6.0)
    
    kreditpe_yes = card_service.add_card(
        name="KreditPe Yes Bank Ace", 
        issuer="Yes Bank", 
        card_type="Visa", 
        base_reward_rate=2.0,
        member_id=user.id
    )
    
    # 5. Model Monthly Spends (Mocked as historical data for the last 30 days)
    console.print("[yellow]Phase 1: Modeling Monthly Spend Profile (₹1.5L)...[/yellow]")
    
    # Spends: 1.5L per month
    # Groceries - 30K
    for i in range(1, 7): # 6 grocery runs of 5k
        trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=i*4), "BigBasket", 5000.0, "Groceries")
    
    # Shopping (Amazon/Myntra) - 50K
    trans_service.add_transaction(amazon_pay.id, datetime.now() - timedelta(days=5), "Amazon India", 35000.0, "Shopping")
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=12), "Myntra", 15000.0, "Shopping")
    
    # Travel - 20K
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=15), "Indigo Flights", 18000.0, "Travel")
    trans_service.add_transaction(emeralde_addon.id, datetime.now() - timedelta(days=2), "Uber", 2000.0, "Travel")
    
    # Fuel - 20K
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=1), "HP Petrol Pump", 10000.0, "Fuel")
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=14), "Bharat Petroleum", 10000.0, "Fuel")
    
    # Online F&B - 10K
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=3), "Zomato", 5000.0, "Dining")
    trans_service.add_transaction(emeralde_addon.id, datetime.now() - timedelta(days=8), "Swiggy", 5000.0, "Dining")
    
    # Misc - 20K
    trans_service.add_transaction(emeralde.id, datetime.now() - timedelta(days=20), "General Medical", 20000.0, "Health")

    # 6. Run Optimization Logic for New Large Spends
    console.print("\n[bold green]--- Optimization Recommendations ---[/bold green]")
    
    categories_to_test = [
        ("Shopping", 25000),
        ("Travel", 40000),
        ("Dining", 5000)
    ]
    
    table = Table(title="Purchase Strategy")
    table.add_column("Category", style="cyan")
    table.add_column("Amount", style="white")
    table.add_column("Best Card", style="bold green")
    table.add_column("Rate", style="magenta")
    
    for cat, amt in categories_to_test:
        rec = opt_service.recommend_card(amt, cat)
        table.add_row(cat, f"₹{amt:,}", rec.card_name, f"{rec.effective_rate:.1f}%")
        
    console.print(table)
    
    # 7. Portfolio Summary
    console.print("\n[yellow]Phase 2: Monthly Spending Summary (₹1.5L Total)[/yellow]")
    breakdown = trans_service.get_spending_by_category()
    summary_table = Table()
    summary_table.add_column("Category")
    summary_table.add_column("Total Spent")
    for cat, amt in sorted(breakdown.items(), key=lambda x: x[1], reverse=True):
        summary_table.add_row(cat, f"₹{amt:,.2f}")
    console.print(summary_table)

    db.close()
    console.rule("[bold green]Success[/bold green]")

if __name__ == "__main__":
    run_real_world_preview()
