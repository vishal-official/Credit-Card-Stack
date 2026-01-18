from sqlalchemy.orm import Session
from cardstack.core.models import Card, RewardCategory, Milestone
from cardstack.services.milestone_service import MilestoneService
from typing import List, Optional, Dict, Any
from dataclasses import dataclass

@dataclass
class Recommendation:
    card_id: int
    card_name: str
    expected_rewards: float
    reasoning: str
    effective_rate: float

class OptimizationService:
    def __init__(self, db: Session):
        self.db = db
        self.milestone_service = MilestoneService(db)

    def recommend_card(self, amount: float, category: str) -> Recommendation:
        cards = self.db.query(Card).filter(Card.status == "active").all()
        best_rec = None
        highest_score = -1.0
        
        for card in cards:
            # 1. Base potential rewards
            rate = self._get_reward_rate(card, category)
            base_rewards = amount * (rate / 100.0)
            
            # 2. Milestone impact
            milestone_bonus = 0.0
            milestones = self.milestone_service.get_milestone_progress(card.id)
            
            reasoning = [f"Base rate for {category}: {rate}%"]
            
            for m_data in milestones:
                m = m_data["milestone"]
                if not m.achieved and m_data["remaining"] > 0:
                    # If this purchase helps reach a milestone, it's very valuable
                    if amount >= m_data["remaining"]:
                        milestone_bonus += (m.reward_value or 0) * 0.8 # Weight milestone heavily
                        reasoning.append(f"Completes milestone: {m.reward_description}")
                    elif amount >= (m_data["remaining"] * 0.2):
                        # Significant progress
                        milestone_bonus += (m.reward_value or 0) * 0.2
                        reasoning.append(f"Significant progress toward milestone: {m.reward_description}")

            score = base_rewards + milestone_bonus
            
            if score > highest_score:
                highest_score = score
                best_rec = Recommendation(
                    card_id=card.id,
                    card_name=card.name,
                    expected_rewards=base_rewards,
                    reasoning="; ".join(reasoning),
                    effective_rate=(score / amount) * 100 if amount > 0 else rate
                )
                
        return best_rec

    def _get_reward_rate(self, card: Card, category: str) -> float:
        # Check specific category rewards
        rc = self.db.query(RewardCategory).filter(
            RewardCategory.card_id == card.id,
            RewardCategory.category.ilike(category)
        ).first()
        
        if rc:
            return rc.reward_rate
        return card.base_reward_rate
