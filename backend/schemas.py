from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class ParentCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    password: str


class ParentResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    is_active: bool

    class Config:
        from_attributes = True


class LearnerCreate(BaseModel):
    full_name: str
    date_of_birth: Optional[datetime] = None
    grade: str = "Grade Four"


class LearnerResponse(BaseModel):
    id: int
    parent_id: int
    full_name: str
    date_of_birth: Optional[datetime]
    grade: str
    is_active: bool

    class Config:
        from_attributes = True
