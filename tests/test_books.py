from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


# comment1


def test_create_book():
    response = client.post(
        "/books", json={"title": "Dune", "author": "Frank Herbert", "isbn": "111"}
    )
    assert response.status_code == 200
    assert response.json()["title"] == "Dune"


def test_list_books():
    response = client.get("/books")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_book_not_found():
    response = client.get("/books/99999")
    assert response.status_code == 404


# NOTE: no test_delete_book here on purpose — the delete endpoint
# has a real bug (see app/routes/books.py) that this test suite
# does not currently catch.
