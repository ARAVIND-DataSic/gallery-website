from sqlalchemy import select

from tests.conftest import TestingSession, register
from app.models import Artist, Artwork, Category, User


def setup_artwork(client):
    headers = register(client, "artist@example.com", "ARTIST")
    db = TestingSession()
    user = db.scalar(select(User).where(User.email == "artist@example.com"))
    artist = Artist(user_id=user.id, display_name="Test Artist", status="APPROVED")
    category = Category(name="Landscape", slug="landscape")
    db.add_all([artist, category])
    db.flush()
    artwork = Artwork(
        id="ember",
        title="Ember Coast",
        artist_id=artist.id,
        category_id=category.id,
        price_cents=4900,
        currency="USD",
        stock=2,
        artwork_type="REPEATABLE_PRINT",
        image_url="https://example.com/ember.svg",
        alt_text="Orange sun",
        status="PUBLISHED",
    )
    db.add(artwork)
    db.commit()
    db.close()
    return headers


def test_cart_quote_and_order(client):
    headers = setup_artwork(client)
    added = client.post("/api/cart/items", headers=headers, json={"artworkId": "ember", "quantity": 2})
    assert added.status_code == 201
    assert added.json()["subtotalCents"] == 9800

    quote = client.post("/api/quotes", headers=headers, json={
        "items": [{"artworkId": "ember", "quantity": 2}]
    })
    assert quote.status_code == 200
    assert quote.json()["subtotalCents"] == 9800

    order = client.post("/api/orders", headers=headers, json={"quoteId": quote.json()["quoteId"]})
    assert order.status_code == 201
    assert order.json()["totalCents"] == 9800
    db = TestingSession()
    artwork = db.get(Artwork, "ember")
    assert artwork.stock == 0
    db.close()


def test_insufficient_stock(client):
    headers = setup_artwork(client)
    response = client.post("/api/cart/items", headers=headers, json={"artworkId": "ember", "quantity": 3})
    assert response.status_code == 409
