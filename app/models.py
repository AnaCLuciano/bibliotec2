from datetime import datetime
from typing import Optional

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    isbn: Mapped[str] = mapped_column(String(13), unique=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(30), default="GENERAL")
    total_copies: Mapped[int] = mapped_column(default=1)
    available_copies: Mapped[int] = mapped_column(default=1)


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    member_type: Mapped[str] = mapped_column(String(20), default="ESTUDIANTE")
    status: Mapped[str] = mapped_column(String(20), default="ACTIVO")
    fines_balance: Mapped[float] = mapped_column(default=0.0)


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    loaned_at: Mapped[datetime]
    due_date: Mapped[datetime]
    returned_at: Mapped[Optional[datetime]] = mapped_column(default=None)
    fine_amount: Mapped[float] = mapped_column(default=0.0)
