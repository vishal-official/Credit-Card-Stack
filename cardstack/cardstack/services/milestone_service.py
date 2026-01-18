from sqlalchemy.orm import Session
from cardstack.core.models import Milestone, Card, Transaction
from typing import List, Optional
from datetime import datetime
from sqlalchemy import func

class MilestoneService:
    def __init__(self, db: Session):
        self.db = db

    def add_milestone(self, card_id: int, threshold_amount: float, reward_description: str, **kwargs) -> Milestone:
        milestone = Milestone(
            card_id=card_id,
            threshold_amount=threshold_amount,
            reward_description=reward_description,
            **kwargs
        )
        self.db.add(milestone)
        self.db.commit()
        self.db.refresh(milestone)
        return milestone

    def get_milestone_progress(self, card_id: int) -> List[dict]:
        milestones = self.db.query(Milestone).filter(Milestone.card_id == card_id).all()
        results = []
        for m in milestones:
            # Calculate spend in the milestone period
            spend = self.db.query(func.sum(Transaction.amount)).filter(
                Transaction.card_id == card_id,
                Transaction.date >= m.period_start,
                Transaction.date <= m.period_end
            ).scalar() or 0.0
            
            results.append({
                "milestone": m,
                "current_spend": spend,
                "remaining": max(0, m.threshold_amount - spend),
                "progress_pct": min(100, (spend / m.threshold_amount) * 100) if m.threshold_amount > 0 else 0
            })
        return results
