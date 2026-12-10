
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Numeric
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from backend.database import Base


class Parent(Base):
    __tablename__ = "parents"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(150), nullable=False)
    email = Column(String(150), unique=True, index=True, nullable=False)
    phone = Column(String(30), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    learners = relationship("Learner", back_populates="parent")
    payments = relationship("Payment", back_populates="parent")
    subscriptions = relationship("Subscription", back_populates="parent")


class Learner(Base):
    __tablename__ = "learners"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    full_name = Column(String(150), nullable=False)
    date_of_birth = Column(DateTime, nullable=True)
    grade = Column(String(50), default="Grade Four")
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    parent = relationship("Parent", back_populates="learners")
    subscriptions = relationship("Subscription", back_populates="learner")


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default="TZS", nullable=False)
    payment_method = Column(String(50), nullable=False)
    transaction_reference = Column(
        String(150),
        unique=True,
        index=True,
        nullable=False
    )
    status = Column(String(30), default="pending", nullable=False)

    payment_date = Column(DateTime(timezone=True), nullable=True)
    verified_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    parent = relationship("Parent", back_populates="payments")
    subscription = relationship(
        "Subscription",
        back_populates="payment",
        uselist=False
    )


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    parent_id = Column(Integer, ForeignKey("parents.id"), nullable=False)
    learner_id = Column(Integer, ForeignKey("learners.id"), nullable=False)
    payment_id = Column(
        Integer,
        ForeignKey("payments.id"),
        unique=True,
        nullable=False
    )

    start_date = Column(DateTime(timezone=True), nullable=False)
    expiry_date = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(30), default="active", nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    parent = relationship("Parent", back_populates="subscriptions")
    learner = relationship("Learner", back_populates="subscriptions")
    payment = relationship("Payment", back_populates="subscription")
