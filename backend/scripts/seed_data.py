from sqlalchemy import select

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import Artist, Artwork, Category, User


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        admin = db.scalar(select(User).where(User.email == "admin@example.com"))
        if not admin:
            admin = User(
                email="admin@example.com",
                password_hash=hash_password("ChangeMe123!"),
                full_name="Demo Administrator",
                role="ADMIN",
            )
            db.add(admin)
            db.flush()

        artist_user = db.scalar(select(User).where(User.email == "artist@example.com"))
        if not artist_user:
            artist_user = User(
                email="artist@example.com",
                password_hash=hash_password("ChangeMe123!"),
                full_name="Demo Artist",
                role="ARTIST",
            )
            db.add(artist_user)
            db.flush()

        artist = db.scalar(select(Artist).where(Artist.user_id == artist_user.id))
        if not artist:
            artist = Artist(
                user_id=artist_user.id,
                display_name="Mira Vale",
                biography="Demo artist biography.",
                status="APPROVED",
            )
            db.add(artist)
            db.flush()

        category = db.scalar(select(Category).where(Category.slug == "landscape"))
        if not category:
            category = Category(name="Landscape", slug="landscape")
            db.add(category)
            db.flush()

        if not db.get(Artwork, "ember"):
            db.add(Artwork(
                id="ember",
                title="Ember Coast",
                description="A sample repeatable print.",
                artist_id=artist.id,
                category_id=category.id,
                price_cents=4900,
                currency="USD",
                stock=10,
                artwork_type="REPEATABLE_PRINT",
                image_url="/images/ember.svg",
                alt_text="Orange sun above layered hills",
                dimensions="36 x 30 cm",
                material="Unframed matte paper",
                status="PUBLISHED",
                featured=True,
            ))
        db.commit()
        print("Seed data created.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
