from sqlalchemy.orm import Session
from cardstack.core.models import Member, Card
from typing import List, Optional

class FamilyService:
    def __init__(self, db: Session):
        self.db = db

    def add_member(self, name: str, relationship: str = None) -> Member:
        member = Member(name=name, member_relationship=relationship)
        self.db.add(member)
        self.db.commit()
        self.db.refresh(member)
        return member

    def list_members(self) -> List[Member]:
        return self.db.query(Member).all()

    def assign_card_to_member(self, card_id: int, member_id: int) -> Optional[Card]:
        card = self.db.query(Card).filter(Card.id == card_id).first()
        if card:
            card.member_id = member_id
            self.db.commit()
            self.db.refresh(card)
        return card

    def get_family_dashboard_data(self) -> List[dict]:
        members = self.list_members()
        data = []
        for m in members:
            data.append({
                "member": m,
                "card_count": len(m.cards)
            })
        return data
