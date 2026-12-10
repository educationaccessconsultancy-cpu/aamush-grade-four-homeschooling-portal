
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from backend.database import get_db
from backend.models import Parent, Learner, Payment, Subscription


router = APIRouter(
    prefix="/payments",
    tags=["Payment Management"]
)


@router.post("/submit")
def submit_payment(
    payload: dict = Body(...),
    db: Session = Depends(get_db)
):
    """Register a payment for administrator verification."""

    parent_id = payload.get("parent_id")
    amount = payload.get("amount")
    payment_method = payload.get("payment_method")
    transaction_reference = payload.get("transaction_reference")

    if not all([parent_id, amount, payment_method, transaction_reference]):
        raise HTTPException(
            status_code=400,
            detail="All payment fields are required."
        )

    parent = db.query(Parent).filter(
        Parent.id == parent_id
    ).first()

    if not parent:
        raise HTTPException(
            status_code=404,
            detail="Parent account not found."
        )

    if db.query(Payment).filter(
        Payment.transaction_reference == transaction_reference
    ).first():
        raise HTTPException(
            status_code=409,
            detail="Transaction reference already exists."
        )

    try:
        payment = Payment(
            parent_id=parent_id,
            amount=amount,
            payment_method=payment_method,
            transaction_reference=transaction_reference,
            status="pending"
        )

        db.add(payment)
        db.commit()
        db.refresh(payment)

        return {
            "message": "Payment submitted for verification.",
            "payment_id": payment.id,
            "status": payment.status
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Payment transaction could not be registered."
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Payment registration failed."
        )
