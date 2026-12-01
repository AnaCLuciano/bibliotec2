# BiblioTec

API REST para gestionar el catálogo, los socios y los préstamos de una biblioteca universitaria.
Stack: Python 3.12 · FastAPI · SQLAlchemy 2 · SQLite.

## Estructura

```
app/
  main.py       punto de entrada de FastAPI
  database.py   engine, sesión y Base de SQLAlchemy
  models.py     tablas: books, members, loans
  schemas.py    esquemas Pydantic de entrada/salida
  services.py   lógica de negocio
  routers.py    endpoints HTTP
  static/       interfaz web (index.html)
tests/          pruebas de humo (pytest)
```

## Ejecutar en local

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interfaz web: http://localhost:8000/ (HTML + JS sin dependencias, servida por la propia API).
Documentación interactiva: http://localhost:8000/docs

## Ejecutar con Docker

```bash
docker compose up --build
```

La base SQLite se persiste en `./data/`.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

## Endpoints principales

| Recurso   | Endpoints |
|-----------|-----------|
| Libros    | `POST/GET /books`, `GET/PUT/DELETE /books/{id}` |
| Socios    | `POST/GET /members`, `GET/PUT/DELETE /members/{id}`, `POST /members/{id}/pay-fines` |
| Préstamos | `POST/GET /loans` (`?active_only=true`), `GET /loans/{id}`, `POST /loans/{id}/return` |
| Meta      | `GET /health` |
