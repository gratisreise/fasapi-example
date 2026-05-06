from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.session import Base, get_db
from app.main import app


SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield


def test_create_post():
    response = client.post(
        "/posts",
        json={"title": "First post", "content": "Hello blog", "published": True},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "First post"
    assert data["content"] == "Hello blog"
    assert data["published"] is True
    assert data["likes_count"] == 0


def test_list_and_read_posts():
    created = client.post(
        "/posts",
        json={"title": "Listed post", "content": "Content"},
    ).json()

    list_response = client.get("/posts")
    read_response = client.get(f"/posts/{created['id']}")

    assert list_response.status_code == 200
    assert list_response.json()[0]["title"] == "Listed post"
    assert read_response.status_code == 200
    assert read_response.json()["id"] == created["id"]


def test_update_post():
    created = client.post(
        "/posts",
        json={"title": "Old", "content": "Old content", "published": True},
    ).json()

    response = client.put(
        f"/posts/{created['id']}",
        json={"title": "New", "content": "New content", "published": False},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "New"
    assert response.json()["published"] is False


def test_patch_post():
    created = client.post(
        "/posts",
        json={"title": "Patch me", "content": "Original", "published": True},
    ).json()

    response = client.patch(f"/posts/{created['id']}", json={"content": "Patched"})

    assert response.status_code == 200
    assert response.json()["title"] == "Patch me"
    assert response.json()["content"] == "Patched"


def test_delete_post():
    created = client.post(
        "/posts",
        json={"title": "Delete me", "content": "Soon gone"},
    ).json()

    delete_response = client.delete(f"/posts/{created['id']}")
    read_response = client.get(f"/posts/{created['id']}")

    assert delete_response.status_code == 204
    assert read_response.status_code == 404


def test_create_and_list_comments():
    created = client.post(
        "/posts",
        json={"title": "Commented post", "content": "Content"},
    ).json()

    create_response = client.post(
        f"/posts/{created['id']}/comments",
        json={"author": "Jane", "content": "Nice post"},
    )
    list_response = client.get(f"/posts/{created['id']}/comments")

    assert create_response.status_code == 201
    assert create_response.json()["author"] == "Jane"
    assert create_response.json()["content"] == "Nice post"
    assert create_response.json()["post_id"] == created["id"]
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["content"] == "Nice post"


def test_delete_comment():
    created = client.post(
        "/posts",
        json={"title": "Comment delete post", "content": "Content"},
    ).json()
    comment = client.post(
        f"/posts/{created['id']}/comments",
        json={"content": "Remove me"},
    ).json()

    delete_response = client.delete(
        f"/posts/{created['id']}/comments/{comment['id']}",
    )
    list_response = client.get(f"/posts/{created['id']}/comments")

    assert delete_response.status_code == 204
    assert list_response.json() == []


def test_comment_post_not_found():
    response = client.post(
        "/posts/999/comments",
        json={"content": "Missing post"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Post not found"


def test_like_and_unlike_post():
    created = client.post(
        "/posts",
        json={"title": "Liked post", "content": "Content"},
    ).json()

    first_like = client.post(f"/posts/{created['id']}/like")
    second_like = client.post(f"/posts/{created['id']}/like")
    read_response = client.get(f"/posts/{created['id']}")
    unlike_response = client.delete(f"/posts/{created['id']}/like")

    assert first_like.status_code == 200
    assert first_like.json()["likes_count"] == 1
    assert second_like.json()["likes_count"] == 2
    assert read_response.json()["likes_count"] == 2
    assert unlike_response.status_code == 200
    assert unlike_response.json()["likes_count"] == 1


def test_unlike_without_existing_like_keeps_count_at_zero():
    created = client.post(
        "/posts",
        json={"title": "No likes", "content": "Content"},
    ).json()

    response = client.delete(f"/posts/{created['id']}/like")

    assert response.status_code == 200
    assert response.json()["likes_count"] == 0
