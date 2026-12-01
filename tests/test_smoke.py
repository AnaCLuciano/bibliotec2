import os
import tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from datetime import timedelta  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from app import models, services  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def _book(isbn="9781234567890", copies=1):
    return client.post("/books", json={"isbn": isbn, "title": "Clean Code", "author": "R. Martin", "total_copies": copies})


def _member(email="ana@escom.mx"):
    return client.post("/members", json={"name": "Ana", "email": email})


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_isbn_invalido():
    assert _book(isbn="123").status_code == 422


def test_flujo_prestamo_y_devolucion():
    book = _book("9780000000011", copies=1).json()
    member = _member("flujo@escom.mx").json()
    loan = client.post("/loans", json={"book_id": book["id"], "member_id": member["id"]})
    assert loan.status_code == 201
    assert client.get(f"/books/{book['id']}").json()["available_copies"] == 0
    assert client.delete(f"/books/{book['id']}").status_code == 409
    ret = client.post(f"/loans/{loan.json()['id']}/return")
    assert ret.status_code == 200 and ret.json()["fine_amount"] == 0
    assert client.post(f"/loans/{loan.json()['id']}/return").status_code == 409


def test_multa_por_retraso():
    book = _book("9780000000028").json()
    member = _member("multa@escom.mx").json()
    loan = client.post("/loans", json={"book_id": book["id"], "member_id": member["id"]}).json()
    with SessionLocal() as db:
        row = db.get(models.Loan, loan["id"])
        row.due_date = services.now() - timedelta(days=3, hours=1)
        db.commit()
    ret = client.post(f"/loans/{loan['id']}/return").json()
    assert ret["fine_amount"] == 15.0


def test_interfaz_web_disponible():
    res = client.get("/")
    assert res.status_code == 200 and "<title>" in res.text
