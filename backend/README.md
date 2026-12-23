# Artwork Marketplace Backend

Python 3.11+ FastAPI backend for the Gallery Website. It adds JWT authentication, artist and artwork management, carts, server-side quotes, orders, inventory reservation, mock payments and admin APIs. Frontend files are not modified.

## Stack

- FastAPI and Uvicorn
- SQLAlchemy 2
- PostgreSQL with Alembic; isolated SQLite is used for tests
- Pydantic 2
- python-jose and bcrypt/passlib

## Setup

```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `DATABASE_URL`, `JWT_SECRET_KEY` and CORS origins in `.env`. Generate a secret locally:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

PostgreSQL example:

```text
postgresql+psycopg://marketplace:change-me@127.0.0.1:5432/artwork_marketplace
```

Migrate and seed:

```powershell
alembic upgrade head
python scripts\seed_data.py
```

The seed script uses demo-only accounts with the password `ChangeMe123!`; change or remove them before deployment.

Start:

```powershell
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`, `http://127.0.0.1:8000/openapi.json` and `http://127.0.0.1:8000/health`.

Docker:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

## Environment variables

- `APP_NAME`, `APP_ENV`, `DEBUG`
- `DATABASE_URL`
- `JWT_SECRET_KEY`, `JWT_ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ORIGINS`
- `DEFAULT_CURRENCY`, `SHIPPING_CENTS`, `TAX_BPS`, `QUOTE_EXPIRE_MINUTES`
- `PAYMENT_PROVIDER`, `PAYMENT_SECRET_KEY`, `PAYMENT_WEBHOOK_SECRET`

Development defaults use USD, free shipping and zero tax. These are explicit demo assumptions, not production fulfillment rules.

## API map

`POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/logout`, `GET/PATCH /api/auth/me`, `POST /api/auth/change-password`

`GET /api/users/{user_id}`; `POST/PATCH /api/artists/me`; `GET /api/artists`; `POST /api/artists/{id}/approve`

`GET/POST/PATCH/DELETE /api/artworks`; public `GET /api/artworks` preserves the frontend field names (`priceCents`, `imageUrl`, `alt`, and so on).

`GET/POST /api/categories`; `GET /api/cart`; cart item add/update/remove/clear operations.

`POST /api/quotes`; `POST/GET /api/orders`; `POST /api/orders/{id}/cancel`.

`POST /api/payments/initiate`; `POST /api/payments/webhooks/mock`; mock webhook only marks an order paid after an accepted event.

All `/api/admin/*` routes require the `ADMIN` role.

## Quote and order lifecycle

Quotes copy database prices and inventory availability into an immutable snapshot. Shipping and tax are read from configuration. Quotes expire after `QUOTE_EXPIRE_MINUTES`. Creating an order requires a matching, unexpired quote and atomically deducts inventory. A second order for the same quote is rejected. Cancellation before shipped/delivered restores stock once.

The mock payment provider does not collect money. Production integration must verify provider signatures and configure a hosted provider before checkout is enabled.

## Testing

```powershell
pytest -v
```

Tests use a disposable SQLite database and do not access PostgreSQL. Current coverage includes registration, login, invalid tokens, artwork creation/validation, cart stock checks, quote pricing, order inventory deduction and object-level authorization.

## Frontend integration

The existing frontend remains local-only and must not receive API metadata as inline markup. To integrate:

- Replace local `prints` loading in `frontend/collection.js` with `GET /api/artworks`, while retaining the existing field names.
- Map image URLs to `<img src=...>` or an SVG renderer only for trusted local URLs.
- Continue browser saved IDs and cart storage, then call `POST /api/quotes` for review totals.
- Call `POST /api/cart/items`, `PATCH /api/cart/items/{id}`, and `DELETE /api/cart/items/{id}` for account cart synchronization.
- Call `POST /api/orders` with a quote ID after explicitly confirming checkout policy. Payments remain disabled until a hosted provider is approved.
- Existing visual behavior, keyboard navigation and Node tests should be re-run; no frontend files are changed by this backend implementation.

## Security and limitations

JWT tokens are bearer access tokens with an expiry. The logout route is a client-side logout strategy; production distributed revocation requires a token blocklist or short-lived session model. Passwords use bcrypt. SQLAlchemy parameterization prevents SQL injection. Remote image strings are validated as URLs in API schemas, but operations outside the existing trusted frontend must add image-host allowlisting and malware/content checks.

Before production, approve fulfillment/shipping/tax/currency rules, hosted payment provider choice, artist approval workflow, address collection, and refund/partial-cancel policy.
