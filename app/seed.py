"""Datos de ejemplo para BiblioTec. Se cargan al iniciar solo si la base está vacía."""
from datetime import timedelta

from sqlalchemy.orm import Session

from . import models, schemas, services
from .database import SessionLocal

BOOKS = [
    ("9780132350884", "Clean Code", "Robert C. Martin", "PROGRAMACION", 3),
    ("9780135957059", "The Pragmatic Programmer", "Andrew Hunt y David Thomas", "PROGRAMACION", 2),
    ("9780201633610", "Design Patterns", "Erich Gamma et al.", "PROGRAMACION", 1),
    ("9780262046305", "Introduction to Algorithms", "Thomas H. Cormen et al.", "ALGORITMOS", 4),
    ("9780134610993", "Artificial Intelligence: A Modern Approach", "Stuart Russell y Peter Norvig", "INTELIGENCIA ARTIFICIAL", 3),
    ("9780262035613", "Deep Learning", "Ian Goodfellow et al.", "INTELIGENCIA ARTIFICIAL", 2),
    ("9781492032649", "Hands-On Machine Learning", "Aurélien Géron", "INTELIGENCIA ARTIFICIAL", 2),
    ("9781285740621", "Calculus: Early Transcendentals", "James Stewart", "MATEMATICAS", 3),
    ("9781259676512", "Discrete Mathematics and Its Applications", "Kenneth H. Rosen", "MATEMATICAS", 2),
    ("9780132126953", "Computer Networks", "Andrew S. Tanenbaum", "REDES", 2),
    ("9786070000011", "Enciclopedia de Ingeniería (consulta en sala)", "Varios autores", "REFERENCIA", 1),
]

MEMBERS = [
    ("Ana Torres", "ana.torres@escom.mx", "ESTUDIANTE"),
    ("Luis Hernández", "luis.hernandez@escom.mx", "ESTUDIANTE"),
    ("Mariana Cruz", "mariana.cruz@escom.mx", "ESTUDIANTE"),
    ("Carlos Ramírez", "carlos.ramirez@escom.mx", "ESTUDIANTE"),
    ("Dra. Elena Vázquez", "elena.vazquez@escom.mx", "DOCENTE"),
    ("Dr. Jorge Medina", "jorge.medina@escom.mx", "DOCENTE"),
]


def _new_loan(db, book, member):
    return services.create_loan(db, schemas.LoanCreate(book_id=book.id, member_id=member.id))


def _backdate(db, loan, days_ago, extra_hours=0):
    loan.loaned_at = services.now() - timedelta(days=days_ago, hours=extra_hours)
    loan.due_date = loan.loaned_at + timedelta(days=services.LOAN_DAYS)
    db.commit()


def _active(db, book, member, days_ago):
    _backdate(db, _new_loan(db, book, member), days_ago)


def _on_time(db, book, member, days_ago, kept_days):
    loan = _new_loan(db, book, member)
    services.return_loan(db, loan.id)  # se devuelve de inmediato: sin multa
    _backdate(db, loan, days_ago)
    loan.returned_at = loan.loaned_at + timedelta(days=kept_days)
    db.commit()


def _late(db, book, member, late_days):
    loan = _new_loan(db, book, member)
    _backdate(db, loan, services.LOAN_DAYS + late_days, extra_hours=1)
    services.return_loan(db, loan.id)  # calcula multa y suspensión con las reglas del sistema
    loan.returned_at = loan.due_date + timedelta(days=late_days)
    db.commit()


def seed(db: Session) -> None:
    b = {}
    for isbn, title, author, category, copies in BOOKS:
        b[title] = services.create_book(
            db, schemas.BookCreate(isbn=isbn, title=title, author=author, category=category, total_copies=copies)
        )
    m = {}
    for name, email, kind in MEMBERS:
        m[name.split()[-2] if name.startswith(("Dr", "Dra")) else name.split()[0]] = services.create_member(
            db, schemas.MemberCreate(name=name, email=email, member_type=kind)
        )

    # Préstamos vigentes
    _active(db, b["Clean Code"], m["Ana"], 3)
    _active(db, b["Deep Learning"], m["Ana"], 5)
    _active(db, b["Introduction to Algorithms"], m["Luis"], 8)
    _active(db, b["Artificial Intelligence: A Modern Approach"], m["Luis"], 12)
    _active(db, b["Hands-On Machine Learning"], m["Mariana"], 2)
    _active(db, b["Calculus: Early Transcendentals"], m["Carlos"], 20)  # vencido hace 6 días
    _active(db, b["Design Patterns"], m["Elena"], 4)  # único ejemplar: queda sin disponibles
    _active(db, b["Computer Networks"], m["Elena"], 1)
    _active(db, b["Discrete Mathematics and Its Applications"], m["Elena"], 9)

    # Historial
    _on_time(db, b["The Pragmatic Programmer"], m["Mariana"], 40, 10)
    _on_time(db, b["Discrete Mathematics and Its Applications"], m["Ana"], 30, 7)
    _late(db, b["The Pragmatic Programmer"], m["Ana"], 3)  # multa de $15
    _late(db, b["Calculus: Early Transcendentals"], m["Jorge"], 12)  # multa de $60 -> suspensión automática
    services.pay_fines(db, m["Jorge"].id, schemas.PayFines(amount=5))


def seed_if_empty() -> None:
    with SessionLocal() as db:
        if db.query(models.Book).count() == 0 and db.query(models.Member).count() == 0:
            seed(db)
