# Gallery Website - Database Documentation

## 1. Introduction
This folder manages database documentation, development fixtures,
and database-related responsibilities for the Gallery Website marketplace.

## 2. Existing Database Technology
- Python
- SQLAlchemy ORM
- Alembic migrations

## 3. Existing Database Tables
- users
- artists
- categories
- artworks
- carts
- cart_items
- quotes
- quote_items
- orders
- order_items
- payments
- payment_events

## 4. Database Responsibilities
- Maintain database schema documentation.
- Review database constraints.
- Maintain stable artwork IDs.
- Prepare development fixtures.
- Test migrations and rollback.
- Document database recovery procedures.

## 5. Existing Seed Script
Location: backend/scripts/seed_data.py

## 6. Migration Location

Alembic configuration: backend/alembic.ini

Migration files: database/migrations/versions/

Migration environment: database/migrations/env.py

## 7. Pending Reviews
- Original artwork inventory limit.
- Order and quote quantity validation.
- Nonnegative payment amounts.
- Migration and model consistency.
- Artwork indexes.

## 8. Important
Coordinate schema changes with the backend developer before
modifying shared database models or migrations.

