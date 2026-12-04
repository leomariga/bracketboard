"""HTTP layer: one module per feature, each with an APIRouter, included in app.main.

Routes only handle HTTP: parse input with schemas, call services, return schemas.
No business rules and no database queries here.
"""
