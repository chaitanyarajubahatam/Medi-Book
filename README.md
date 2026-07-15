# Book Library API

A REST API for managing a small book library. Supports creating, listing,
retrieving, and deleting books, with basic validation.

## Stack
- FastAPI
- SQLAlchemy (SQLite for local dev)
- pytest

## Run locally
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run tests
```bash
pytest
```

## CI
The automated test workflow installs `requirements.txt` before running `pytest`.
