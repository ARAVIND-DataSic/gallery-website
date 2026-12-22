from pydantic import BaseModel, Field, HttpUrl


class CategoryCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)


class CategoryResponse(BaseModel):
    id: str
    name: str
    slug: str

    model_config = {"from_attributes": True}


class ArtistCreate(BaseModel):
    display_name: str = Field(min_length=2, max_length=200)
    biography: str | None = Field(default=None, max_length=5000)
    profile_image_url: HttpUrl | None = None
    website_url: HttpUrl | None = None
    instagram_url: HttpUrl | None = None


class ArtistUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=2, max_length=200)
    biography: str | None = Field(default=None, max_length=5000)
    profile_image_url: HttpUrl | None = None
    website_url: HttpUrl | None = None
    instagram_url: HttpUrl | None = None


class ArtistResponse(BaseModel):
    id: str
    user_id: str
    display_name: str
    biography: str | None
    profile_image_url: str | None
    website_url: str | None
    instagram_url: str | None
    status: str

    model_config = {"from_attributes": True}


class ArtworkCreate(BaseModel):
    id: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_-]+$")
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    category_id: str
    price_cents: int = Field(ge=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    stock: int = Field(ge=0)
    artwork_type: str = "REPEATABLE_PRINT"
    image_url: HttpUrl
    alt_text: str = Field(min_length=1, max_length=500)
    dimensions: str | None = Field(default=None, max_length=200)
    material: str | None = Field(default=None, max_length=200)
    featured: bool = False


class ArtworkUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=5000)
    category_id: str | None = None
    price_cents: int | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    artwork_type: str | None = None
    image_url: HttpUrl | None = None
    alt_text: str | None = Field(default=None, min_length=1, max_length=500)
    dimensions: str | None = None
    material: str | None = None
    status: str | None = None
    featured: bool | None = None


class ArtworkListResponse(BaseModel):
    id: str
    title: str
    artist: str
    category: str
    priceCents: int
    currency: str
    stock: int
    format: str | None
    imageUrl: str
    alt: str
    artworkType: str
    status: str
