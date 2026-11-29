"""Lógica de negocio de BiblioTec."""
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session

from . import models, schemas

LOAN_DAYS = 14
MAX_ACTIVE_LOANS = 3
FINE_PER_DAY = 5.0
SUSPENSION_THRESHOLD = 50.0
MEMBER_TYPES = {"ESTUDIANTE", "DOCENTE"}


def now() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


# ---------------------------------------------------------------- libros
def create_book(db: Session, data: schemas.BookCreate) -> models.Book:
    if not (len(data.isbn) == 13 and data.isbn.isdigit()):
        raise HTTPException(422, "El ISBN debe tener exactamente 13 dígitos")
    if db.query(models.Book).filter_by(isbn=data.isbn).first():
        raise HTTPException(409, "Ya existe un libro con ese ISBN")
    if data.total_copies < 1:
        raise HTTPException(422, "El libro debe tener al menos 1 ejemplar")
    book = models.Book(**data.model_dump(), available_copies=data.total_copies)
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


def get_book(db: Session, book_id: int) -> models.Book:
    book = db.get(models.Book, book_id)
    if not book:
        raise HTTPException(404, "Libro no encontrado")
    return book


def update_book(db: Session, book_id: int, data: schemas.BookUpdate) -> models.Book:
    book = get_book(db, book_id)
    if data.total_copies is not None:
        on_loan = book.total_copies - book.available_copies
        if data.total_copies < on_loan:
            raise HTTPException(409, "No se puede reducir por debajo de los ejemplares prestados")
        book.total_copies = data.total_copies
    for field in ("title", "author", "category"):
        value = getattr(data, field)
        if value is not None:
            setattr(book, field, value)
    db.commit()
    db.refresh(book)
    return book


def delete_book(db: Session, book_id: int) -> None:
    book = get_book(db, book_id)
    active = db.query(models.Loan).filter_by(book_id=book_id, returned_at=None).count()
    if active:
        raise HTTPException(409, "No se puede eliminar un libro con préstamos activos")
    db.delete(book)
    db.commit()


# ---------------------------------------------------------------- socios
def create_member(db: Session, data: schemas.MemberCreate) -> models.Member:
    if "@" not in data.email:
        raise HTTPException(422, "Correo inválido")
    if data.member_type not in MEMBER_TYPES:
        raise HTTPException(422, "Tipo de socio inválido")
    if db.query(models.Member).filter_by(email=data.email).first():
        raise HTTPException(409, "Ya existe un socio con ese correo")
    member = models.Member(**data.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    return member


def get_member(db: Session, member_id: int) -> models.Member:
    member = db.get(models.Member, member_id)
    if not member:
        raise HTTPException(404, "Socio no encontrado")
    return member


def update_member(db: Session, member_id: int, data: schemas.MemberUpdate) -> models.Member:
    member = get_member(db, member_id)
    for field in ("name", "email", "member_type"):
        value = getattr(data, field)
        if value is not None:
            setattr(member, field, value)
    db.commit()
    db.refresh(member)
    return member


def delete_member(db: Session, member_id: int) -> None:
    member = get_member(db, member_id)
    active = db.query(models.Loan).filter_by(member_id=member_id, returned_at=None).count()
    if active:
        raise HTTPException(409, "No se puede eliminar un socio con préstamos activos")
    db.delete(member)
    db.commit()


def pay_fines(db: Session, member_id: int, data: schemas.PayFines) -> models.Member:
    member = get_member(db, member_id)
    if data.amount <= 0:
        raise HTTPException(422, "El monto debe ser mayor a cero")
    member.fines_balance -= data.amount
    db.commit()
    db.refresh(member)
    return member


# ------------------------------------------------------------- préstamos
def create_loan(db: Session, data: schemas.LoanCreate) -> models.Loan:
    member = get_member(db, data.member_id)
    book = get_book(db, data.book_id)

    if member.status == "SUSPENDIDO":
        raise HTTPException(403, "El socio está suspendido y no puede pedir libros")

    active = db.query(models.Loan).filter_by(member_id=member.id, returned_at=None).all()
    if len(active) >= MAX_ACTIVE_LOANS:
        raise HTTPException(409, "El socio alcanzó su límite de préstamos activos")
    if any(loan.book_id == book.id for loan in active):
        raise HTTPException(409, "El socio ya tiene un préstamo activo de este libro")
    if book.available_copies <= 0:
        raise HTTPException(409, "No hay ejemplares disponibles")

    book.available_copies -= 1
    loaned_at = now()
    loan = models.Loan(
        book_id=book.id,
        member_id=member.id,
        loaned_at=loaned_at,
        due_date=loaned_at + timedelta(days=LOAN_DAYS),
    )
    db.add(loan)
    db.commit()
    db.refresh(loan)
    return loan


def get_loan(db: Session, loan_id: int) -> models.Loan:
    loan = db.get(models.Loan, loan_id)
    if not loan:
        raise HTTPException(404, "Préstamo no encontrado")
    return loan


def return_loan(db: Session, loan_id: int) -> models.Loan:
    loan = get_loan(db, loan_id)
    if loan.returned_at is not None:
        raise HTTPException(409, "El préstamo ya fue devuelto")

    returned_at = now()
    loan.returned_at = returned_at
    if returned_at > loan.due_date:
        overdue_days = (returned_at - loan.due_date).days
        loan.fine_amount = overdue_days * FINE_PER_DAY

    member = get_member(db, loan.member_id)
    member.fines_balance += loan.fine_amount
    if member.fines_balance >= SUSPENSION_THRESHOLD:
        member.status = "SUSPENDIDO"

    book = get_book(db, loan.book_id)
    book.available_copies += 1
    db.commit()
    db.refresh(loan)
    return loan
