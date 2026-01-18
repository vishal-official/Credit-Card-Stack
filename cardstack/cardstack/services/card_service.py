from sqlalchemy.orm import Session
from cardstack.core.models import Card, Member, RewardCategory
from typing import List, Optional
from datetime import datetime

class CardService:
    def __init__(self, db: Session):
        self.db = db

    def add_card(self, name: str, issuer: str, **kwargs) -> Card:
        card = Card(name=name, issuer=issuer, **kwargs)
        self.db.add(card)
        self.db.commit()
        self.db.refresh(card)
        return card

    def list_cards(self, member_name: Optional[str] = None) -> List[Card]:
        query = self.db.query(Card)
        if member_name:
            query = query.join(Member).filter(Member.name == member_name)
        return query.all()

    def get_card(self, card_id: int) -> Optional[Card]:
        return self.db.query(Card).filter(Card.id == card_id).first()

    def update_card(self, card_id: int, **kwargs) -> Optional[Card]:
        card = self.get_card(card_id)
        if card:
            for key, value in kwargs.items():
                if hasattr(card, key) and value is not None:
                    setattr(card, key, value)
            self.db.commit()
            self.db.refresh(card)
        return card

    def remove_card(self, card_id: int) -> bool:
        card = self.get_card(card_id)
        if card:
            self.db.delete(card)
            self.db.commit()
            return True
        return False

    def add_reward_category(self, card_id: int, category: str, reward_rate: float, **kwargs):
        rc = RewardCategory(card_id=card_id, category=category, reward_rate=reward_rate, **kwargs)
        self.db.add(rc)
        self.db.commit()
        return rc
