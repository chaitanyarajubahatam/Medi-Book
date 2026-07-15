# Book Library API

A REST API for managing a small book library. Supports creating, listing,
retrieving, and deleting books, with basic validation.

## Stack
- FastAPI
- SQLAlchemy (SQLite for local dev)
- pytest

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Run tests
Activate the virtual environment first, then install dependencies from `requirements.txt` before running pytest:

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
pytest
```

On Windows, activate the virtual environment with:

```bash
.venv\Scripts\activate
python -m pip install -r requirements.txt
pytest
```
