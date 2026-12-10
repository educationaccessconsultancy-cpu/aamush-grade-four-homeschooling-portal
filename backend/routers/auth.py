
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import crud
import schemas
from auth import verify_password, create_access_token
from dependencies import get_db

router = APIRouter(
    prefix="/auth",
    tags=["Parent Authentication"]
)


@router.post("/register", response_model=schemas.ParentResponse)
def register_parent(
    parent: schemas.ParentCreate,
    db: Session = Depends(get_db)
):
    existing_parent = crud.get_parent_by_email(
        db, parent.email
    )

    if existing_parent:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already registered"
        )

    return crud.create_parent(db, parent)


@router.post("/login")
def login_parent(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    parent = crud.get_parent_by_email(
        db, form_data.username
    )

    if not parent or not verify_password(
        form_data.password,
        parent.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    if not parent.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Parent account is awaiting activation"
        )

    access_token = create_access_token(
        data={"sub": str(parent.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
