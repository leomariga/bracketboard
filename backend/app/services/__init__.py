"""Business logic, one module per feature.

Services receive a Session, apply the business rules, call repositories and own the
transaction: a service that changes data ends with `db.commit()`. They know nothing
about HTTP (raise domain exceptions, not HTTPException).
"""
