import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.main import app


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        autocommit=False, autoflush=False, bind=test_engine
    )
    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def _create_book(client, title, author, isbn):
    response = client.post(
        "/books", json={"title": title, "author": author, "isbn": isbn}
    )
    assert response.status_code == 200
    return response.json()


def test_search_books_returns_all_case_insensitive_partial_title_matches(client):
    # Arrange
    _create_book(client, "Dune", "Frank Herbert", "isbn-001")
    _create_book(client, "Children of Dune", "Frank Herbert", "isbn-002")
    _create_book(client, "Foundation", "Isaac Asimov", "isbn-003")
    _create_book(client, "Unrelated Title", "Dune Expert", "isbn-004")

    # Act
    response = client.get("/books/search", params={"q": "dUnE"})

    # Assert
    assert response.status_code == 200
    titles = {book["title"] for book in response.json()}
    assert titles == {"Dune", "Children of Dune"}
    assert all("dune" in book["title"].lower() for book in response.json())


def test_search_books_returns_empty_list_when_no_titles_match(client):
    # Arrange
    _create_book(client, "Dune", "Frank Herbert", "isbn-010")

    # Act
    response = client.get("/books/search", params={"q": "nonexistent-title"})

    # Assert
    assert response.status_code == 200
    assert response.json() == []


def test_search_books_requires_non_empty_query(client):
    # Act
    missing_query_response = client.get("/books/search")
    empty_query_response = client.get("/books/search", params={"q": ""})

    # Assert
    assert missing_query_response.status_code == 422
    assert empty_query_response.status_code == 422
