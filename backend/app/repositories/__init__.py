"""Data access, one module per model: queries and persistence with SQLAlchemy.

Repositories never commit (the service does). For a read-modify-write, prefer one atomic
UPDATE (`update(Item).where(...).values(stock=Item.stock - 1)`); on Postgres, load rows
to change with `.with_for_update()`.
"""
