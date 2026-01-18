from sqlalchemy.orm import Session
from cardstack.core.models import Transaction, Card
from typing import List, Optional
from datetime import datetime

class TransactionService:
    def __init__(self, db: Session):
        self.db = db

    def add_transaction(self, card_id: int, date: datetime, merchant: str, amount: float, category: str = None, **kwargs) -> Transaction:
        transaction = Transaction(
            card_id=card_id,
            date=date,
            merchant=merchant,
            amount=amount,
            category=category,
            **kwargs
        )
        self.db.add(transaction)
        self.db.commit()
        self.db.refresh(transaction)
        return transaction

    def get_transactions(self, card_id: Optional[int] = None, period_start: Optional[datetime] = None, period_end: Optional[datetime] = None) -> List[Transaction]:
        query = self.db.query(Transaction)
        if card_id:
            query = query.filter(Transaction.card_id == card_id)
        if period_start:
            query = query.filter(Transaction.date >= period_start)
        if period_end:
            query = query.filter(Transaction.date <= period_end)
        return query.order_by(Transaction.date.desc()).all()

    def get_spending_by_category(self, card_id: Optional[int] = None) -> dict:
        transactions = self.get_transactions(card_id=card_id)
        summary = {}
        for t in transactions:
            cat = t.category or "Other"
            summary[cat] = summary.get(cat, 0) + t.amount
        return summary
