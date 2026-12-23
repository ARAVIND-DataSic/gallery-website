from sqlalchemy import select

from tests.conftest import TestingSession, register
from app.models import Artist, Category, User


def setup_artist_and_category(client):
    headers = register(client, "artist@example.com", "ARTIST")
    db = TestingSession()
    user = db.scalar(select(User).where(User.email == "artist@example.com"))
    artist = Artist(user_id=user.id, display_name="Test Artist", status="APPROVED")
    category = Category(name="Landscape", slug="landscape")
    db.add_all([artist, category])
    db.commit()
    db.refresh(category)
    db.close()
    return headers, category.id


def test_empty_and_create_artwork(client):
    assert client.get("/api/artworks").json() == []
    headers, category_id = setup_artist_and_category(client)
    response = client.post("/api/artworks", headers=headers, json={
        "id": "ember",
        "title": "Ember Coast",
        "description": "A print",
        "category_id": category_id,
        "price_cents": 4900,
        "currency": "USD",
        "stock": 10,
        "artwork_type": "REPEATABLE_PRINT",
        "image_url": "https://example.com/ember.svg",
        "alt_text": "Orange sun",
        "dimensions": "36 x 30 cm",
    })
    assert response.status_code == 201, response.text
    assert response.json()["id"] == "ember"
    assert client.get("/api/artworks").json()[0]["priceCents"] == 4900


def test_invalid_original_stock_and_filter(client):
    headers, category_id = setup_artist_and_category(client)
    response = client.post("/api/artworks", headers=headers, json={
        "id": "original",
        "title": "Unique Work",
        "category_id": category_id,
        "price_cents": 10000,
        "stock": 2,
        "artwork_type": "ORIGINAL",
        "image_url": "https://example.com/original.jpg",
        "alt_text": "Original artwork",
    })
    assert response.status_code == 400
