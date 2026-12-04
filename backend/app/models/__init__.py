"""SQLAlchemy models, one module per model. Import every model here so Alembic sees it.

Example (models/item.py):

    from sqlalchemy.orm import Mapped, mapped_column

    from app.core.db import Base

    class Item(Base):
        __tablename__ = "items"
        id: Mapped[int] = mapped_column(primary_key=True)
        name: Mapped[str]
        # Optimistic locking for records edited by several users: updates fail with
        # StaleDataError (409) if the row changed since it was read.
        version: Mapped[int] = mapped_column(default=1)
        __mapper_args__ = {"version_id_col": version}

and here: `from app.models.item import Item  # noqa: F401`
"""

from app.models.competition import Competition, Match  # noqa: F401
