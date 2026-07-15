from pydantic import BaseModel


class BookCreate(BaseModel):
    title: str
    author: str
    isbn: str


class BookRead(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    available: bool

    class Config:
        from_attributes = True
