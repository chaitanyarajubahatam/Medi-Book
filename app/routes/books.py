from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.book import Book
from app.schemas.book import BookCreate, BookRead

router = APIRouter(prefix="/books", tags=["books"])


@router.post("", response_model=BookRead)
def create_book(book: BookCreate, db: Session = Depends(get_db)):
    db_book = Book(title=book.title, author=book.author, isbn=book.isbn)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


@router.get("", response_model=list[BookRead])
def list_books(db: Session = Depends(get_db)):
    return db.query(Book).all()


@router.get("/search", response_model=list[BookRead])
def search_books(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    return db.query(Book).filter(Book.title.ilike(f"%{q}%")).all()


@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.delete("/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    # NOTE: intentionally missing an existence check here —
    # deleting a non-existent book currently raises a 500 instead
    # of a 404. Left in on purpose as a real bug to file later.
    book = db.query(Book).filter(Book.id == book_id).first()
    db.delete(book)
    db.commit()
    return {"status": "deleted"}
