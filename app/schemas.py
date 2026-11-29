from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class BookCreate(BaseModel):
    isbn: str
    title: str
    author: str
    category: str = "GENERAL"
    total_copies: int = 1


class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    category: Optional[str] = None
    total_copies: Optional[int] = None


class BookOut(BookCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    available_copies: int


class MemberCreate(BaseModel):
    name: str
    email: str
    member_type: str = "ESTUDIANTE"


class MemberUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    member_type: Optional[str] = None


class MemberOut(MemberCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    fines_balance: float


class PayFines(BaseModel):
    amount: float


class LoanCreate(BaseModel):
    book_id: int
    member_id: int


class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    book_id: int
    member_id: int
    loaned_at: datetime
    due_date: datetime
    returned_at: Optional[datetime] = None
    fine_amount: float
