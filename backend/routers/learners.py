
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import schemas
from dependencies import get_db

router = APIRouter(
    prefix="/learners",
    tags=["Learner Management"]
)


@router.post("/", response_model=schemas.LearnerResponse)
def register_learner(
    learner: schemas.LearnerCreate,
    parent_id: int,
    db: Session = Depends(get_db)
):
    parent = crud.get_parent_by_id(db, parent_id)

    if not parent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parent account not found"
        )

    if not parent.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Parent account is not active"
        )

    return crud.create_learner(
        db=db,
        learner=learner,
        parent_id=parent_id
    )


@router.get("/", response_model=list[schemas.LearnerResponse])
def list_learners(
    parent_id: int,
    db: Session = Depends(get_db)
):
    parent = crud.get_parent_by_id(db, parent_id)

    if not parent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Parent account not found"
        )

    return crud.get_learners_by_parent(
        db=db,
        parent_id=parent_id
    )


@router.get("/{learner_id}", response_model=schemas.LearnerResponse)
def get_learner(
    learner_id: int,
    parent_id: int,
    db: Session = Depends(get_db)
):
    learner = crud.get_learner_by_id(db, learner_id)

    if not learner or learner.parent_id != parent_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Learner not found"
        )

    return learner
