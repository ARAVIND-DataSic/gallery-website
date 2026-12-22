from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.exceptions import ApiError, api_error_handler
from app.routers import admin, artists, artworks, auth, cart, categories, orders, payments, quotes, users

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(ApiError, api_error_handler)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(artists.router)
app.include_router(artworks.router)
app.include_router(categories.router)
app.include_router(cart.router)
app.include_router(quotes.router)
app.include_router(orders.router)
app.include_router(payments.router)
app.include_router(admin.router)


@app.get("/health")
def health():
    return {"status": "ok", "environment": settings.app_env}


@app.on_event("startup")
def create_tables():
    Base.metadata.create_all(bind=engine)
