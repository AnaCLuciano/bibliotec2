from typing import List

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from . import models, schemas, services
from .database import get_db

books = APIRouter(prefix="/books", tags=["books"])
members = APIRouter(prefix="/members", tags=["members"])
loans = APIRouter(prefix="/loans", tags=["loans"])


@books.post("", response_model=schemas.BookOut, status_code=201)
def create_book(data: schemas.BookCreate, db: Session = Depends(get_db)):
    return services.create_book(db, data)


@books.get("", response_model=List[schemas.BookOut])
def list_books(db: Session = Depends(get_db)):
    return db.query(models.Book).all()


@books.get("/{book_id}", response_model=schemas.BookOut)
def get_book(book_id: int, db: Session = Depends(get_db)):
    return services.get_book(db, book_id)


@books.put("/{book_id}", response_model=schemas.BookOut)
def update_book(book_id: int, data: schemas.BookUpdate, db: Session = Depends(get_db)):
    return services.update_book(db, book_id, data)


@books.delete("/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    services.delete_book(db, book_id)
    return Response(status_code=204)


@members.post("", response_model=schemas.MemberOut, status_code=201)
def create_member(data: schemas.MemberCreate, db: Session = Depends(get_db)):
    return services.create_member(db, data)


@members.get("", response_model=List[schemas.MemberOut])
def list_members(db: Session = Depends(get_db)):
    return db.query(models.Member).all()


@members.get("/{member_id}", response_model=schemas.MemberOut)
def get_member(member_id: int, db: Session = Depends(get_db)):
    return services.get_member(db, member_id)


@members.put("/{member_id}", response_model=schemas.MemberOut)
def update_member(member_id: int, data: schemas.MemberUpdate, db: Session = Depends(get_db)):
    return services.update_member(db, member_id, data)


@members.delete("/{member_id}", status_code=204)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    services.delete_member(db, member_id)
    return Response(status_code=204)


@members.post("/{member_id}/pay-fines", response_model=schemas.MemberOut)
def pay_fines(member_id: int, data: schemas.PayFines, db: Session = Depends(get_db)):
    return services.pay_fines(db, member_id, data)


@loans.post("", response_model=schemas.LoanOut, status_code=201)
def create_loan(data: schemas.LoanCreate, db: Session = Depends(get_db)):
    return services.create_loan(db, data)


@loans.get("", response_model=List[schemas.LoanOut])
def list_loans(active_only: bool = False, db: Session = Depends(get_db)):
    query = db.query(models.Loan)
    if active_only:
        query = query.filter(models.Loan.returned_at.is_(None))
    return query.all()


@loans.get("/{loan_id}", response_model=schemas.LoanOut)
def get_loan(loan_id: int, db: Session = Depends(get_db)):
    return services.get_loan(db, loan_id)


@loans.post("/{loan_id}/return", response_model=schemas.LoanOut)
def return_loan(loan_id: int, db: Session = Depends(get_db)):
    return services.return_loan(db, loan_id)
