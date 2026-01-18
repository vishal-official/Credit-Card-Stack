from datetime import datetime
from typing import List, Optional
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, Date, DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    member_relationship: Mapped[Optional[str]] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    cards: Mapped[List["Card"]] = relationship(back_populates="member")

class Card(Base):
    __tablename__ = "cards"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    issuer: Mapped[str] = mapped_column(String(100))
    card_type: Mapped[Optional[str]] = mapped_column(String(50)) # Visa, MC, Amex
    issued_date: Mapped[Optional[datetime]] = mapped_column(Date)
    credit_limit: Mapped[Optional[float]] = mapped_column(Float)
    annual_fee: Mapped[float] = mapped_column(Float, default=0.0)
    fee_waiver_threshold: Mapped[Optional[float]] = mapped_column(Float)
    billing_day: Mapped[Optional[int]] = mapped_column(Integer)
    base_reward_rate: Mapped[float] = mapped_column(Float, default=1.0)
    status: Mapped[str] = mapped_column(String(20), default="active")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

    member_id: Mapped[Optional[int]] = mapped_column(ForeignKey("members.id"))
    member: Mapped[Optional["Member"]] = relationship(back_populates="cards")

    reward_categories: Mapped[List["RewardCategory"]] = relationship(back_populates="card", cascade="all, delete-orphan")
    milestones: Mapped[List["Milestone"]] = relationship(back_populates="card", cascade="all, delete-orphan")
    transactions: Mapped[List["Transaction"]] = relationship(back_populates="card")

class RewardCategory(Base):
    __tablename__ = "reward_categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id"))
    category: Mapped[str] = mapped_column(String(50), nullable=False) # dining, travel, etc.
    reward_rate: Mapped[float] = mapped_column(Float)
    cap_amount: Mapped[Optional[float]] = mapped_column(Float)
    cap_period: Mapped[Optional[str]] = mapped_column(String(20)) # monthly, annual

    card: Mapped["Card"] = relationship(back_populates="reward_categories")

class Milestone(Base):
    __tablename__ = "milestones"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id"))
    threshold_amount: Mapped[float] = mapped_column(Float)
    reward_description: Mapped[str] = mapped_column(String(200))
    reward_value: Mapped[Optional[float]] = mapped_column(Float)
    period_type: Mapped[str] = mapped_column(String(20)) # quarterly, annual
    period_start: Mapped[datetime] = mapped_column(Date)
    period_end: Mapped[datetime] = mapped_column(Date)
    achieved: Mapped[bool] = mapped_column(Boolean, default=False)

    card: Mapped["Card"] = relationship(back_populates="milestones")

class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    card_id: Mapped[int] = mapped_column(ForeignKey("cards.id"))
    date: Mapped[datetime] = mapped_column(Date, nullable=False)
    merchant: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(50))
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    rewards_earned: Mapped[float] = mapped_column(Float, default=0.0)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    card: Mapped["Card"] = relationship(back_populates="transactions")

class AgentHistory(Base):
    __tablename__ = "agent_history"

    id: Mapped[int] = mapped_column(primary_key=True)
    timestamp: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    user_input: Mapped[str] = mapped_column(Text, nullable=False)
    agent_response: Mapped[str] = mapped_column(Text, nullable=False)
    context: Mapped[Optional[dict]] = mapped_column(JSON)
