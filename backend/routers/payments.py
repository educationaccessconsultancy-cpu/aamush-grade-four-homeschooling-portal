
import os
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

from fastapi import APIRouter, Depends, HTTPException, Body, Header
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

try:
    from ..dependencies import get_db
    from ..models import Parent, Learner, Payment, Subscription
except ImportError:
    from dependencies import get_db
    from models import Parent, Learner, Payment, Subscription


router = APIRouter(
    prefix="/payments",
    tags=["Payment Management"]
)


@router.post("/submit")
def submit_payment(
    payload: dict = Body(...),
    db: Session = Depends(get_db)
):
    """Register a payment for verification."""

    try:
        parent_id = int(payload.get("parent_id"))
        learner_id = int(payload.get("learner_id"))
        amount = Decimal(str(payload.get("amount")))
    except (TypeError, ValueError, InvalidOperation):
        raise HTTPException(
            status_code=400,
            detail="Invalid parent, learner or payment amount."
        )

    if amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Payment amount must be greater than zero."
        )

    payment_method = payload.get("payment_method")
    transaction_reference = payload.get("transaction_reference")
    currency = payload.get("currency", "TZS")

    if not payment_method or not transaction_reference:
        raise HTTPException(
            status_code=400,
            detail="Payment method and transaction reference are required."
        )

    parent = db.query(Parent).filter(
        Parent.id == parent_id
    ).first()

    if not parent:
        raise HTTPException(
            status_code=404,
            detail="Parent account not found."
        )

    learner = db.query(Learner).filter(
        Learner.id == learner_id,
        Learner.parent_id == parent_id
    ).first()

    if not learner:
        raise HTTPException(
            status_code=404,
            detail="Learner not found under this parent account."
        )

    existing_payment = db.query(Payment).filter(
        Payment.transaction_reference == transaction_reference
    ).first()

    if existing_payment:
        raise HTTPException(
            status_code=409,
            detail="This transaction reference has already been submitted."
        )

    payment = Payment(
        parent_id=parent_id,
        amount=amount,
        currency=currency,
        payment_method=payment_method,
        transaction_reference=transaction_reference,
        status="pending"
    )

    db.add(payment)

    try:
        db.commit()
        db.refresh(payment)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Transaction reference already exists."
        )

    return {
        "message": "Payment submitted successfully. Awaiting verification.",
        "payment_id": payment.id,
        "transaction_reference": payment.transaction_reference,
        "amount": str(payment.amount),
        "currency": payment.currency,
        "status": payment.status
    }


@router.post("/{payment_id}/verify")
def verify_payment(
    payment_id: int,
    payload: dict = Body(...),
    x_admin_verification_key: str = Header(
        default=None,
        alias="X-Admin-Verification-Key"
    ),
    db: Session = Depends(get_db)
):
    """Verify a payment and activate the associated subscription."""

    verification_key = os.getenv("PAYMENT_VERIFICATION_KEY")

    if not verification_key:
        raise HTTPException(
            status_code=503,
            detail="Payment verification is not configured."
        )

    if not x_admin_verification_key or not __import__(
        "hmac"
    ).compare_digest(
        x_admin_verification_key,
        verification_key
    ):
        raise HTTPException(
            status_code=403,
            detail="Payment verification access denied."
        )

    try:
        learner_id = int(payload.get("learner_id"))
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="A valid learner_id is required."
        )

    payment = db.query(Payment).filter(
        Payment.id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment record not found."
        )

    if payment.status == "verified":
        subscription = db.query(Subscription).filter(
            Subscription.payment_id == payment.id
        ).first()

        return {
            "message": "Payment has already been verified.",
            "payment_id": payment.id,
            "status": payment.status,
            "subscription_id": subscription.id if subscription else None
        }

    if payment.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="Only pending payments can be verified."
        )

    learner = db.query(Learner).filter(
        Learner.id == learner_id,
        Learner.parent_id == payment.parent_id
    ).first()

    if not learner:
        raise HTTPException(
            status_code=404,
            detail="Learner does not belong to this payment's parent."
        )

    existing_subscription = db.query(Subscription).filter(
        Subscription.payment_id == payment.id
    ).first()

    if existing_subscription:
        raise HTTPException(
            status_code=409,
            detail="A subscription already exists for this payment."
        )

    now = datetime.now(timezone.utc)
    expiry = now + timedelta(days=30)

    payment.status = "verified"
    payment.payment_date = now
    payment.verified_at = now

    subscription = Subscription(
        parent_id=payment.parent_id,
        learner_id=learner.id,
        payment_id=payment.id,
        start_date=now,
        expiry_date=expiry,
        status="active"
    )

    db.add(subscription)

    try:
        db.commit()
        db.refresh(subscription)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Subscription could not be created."
        )

    return {
        "message": "Payment verified and subscription activated.",
        "payment_id": payment.id,
        "subscription_id": subscription.id,
        "learner_id": learner.id,
        "payment_status": payment.status,
        "subscription_status": subscription.status,
        "start_date": now.isoformat(),
        "expiry_date": expiry.isoformat()
    }


@router.get("/status/{payment_id}")
def get_payment_status(
    payment_id: int,
    parent_id: int,
    db: Session = Depends(get_db)
):
    """Retrieve payment status for the owning parent."""

    payment = db.query(Payment).filter(
        Payment.id == payment_id,
        Payment.parent_id == parent_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=404,
            detail="Payment record not found."
        )

    subscription = db.query(Subscription).filter(
        Subscription.payment_id == payment.id
    ).first()

    return {
        "payment_id": payment.id,
        "parent_id": payment.parent_id,
        "amount": str(payment.amount),
        "currency": payment.currency,
        "transaction_reference": payment.transaction_reference,
        "payment_status": payment.status,
        "subscription_status": (
            subscription.status if subscription else None
        ),
        "expiry_date": (
            subscription.expiry_date.isoformat()
            if subscription and subscription.expiry_date
            else None
        )
    }
