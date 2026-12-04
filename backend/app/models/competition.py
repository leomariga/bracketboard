from datetime import UTC, datetime

from sqlalchemy import ForeignKey, String, Text, false
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


def _now() -> datetime:
    return datetime.now(UTC)


class Competition(Base):
    """A single-elimination bracket. Anyone can view it; editing needs the passphrase."""

    __tablename__ = "competitions"

    id: Mapped[int] = mapped_column(primary_key=True)
    public_id: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    title: Mapped[str] = mapped_column(String(100))
    size: Mapped[int]  # number of participants (players or pairs), a power of two
    doubles: Mapped[bool] = mapped_column(default=False, server_default=false())
    rules: Mapped[str] = mapped_column(Text, default="", server_default="")  # Markdown
    champion: Mapped[str] = mapped_column(String(60), default="")
    champion2: Mapped[str] = mapped_column(String(60), default="", server_default="")
    passphrase_hash: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(default=_now)
    updated_at: Mapped[datetime] = mapped_column(default=_now, onupdate=_now)

    matches: Mapped[list["Match"]] = relationship(
        back_populates="competition",
        cascade="all, delete-orphan",
        order_by="(Match.round, Match.position)",
    )


class Match(Base):
    """One match of a competition. Round 0 is the first round; the last round is the final."""

    __tablename__ = "matches"

    id: Mapped[int] = mapped_column(primary_key=True)
    competition_id: Mapped[int] = mapped_column(
        ForeignKey("competitions.id", ondelete="CASCADE"), index=True
    )
    round: Mapped[int]
    position: Mapped[int]
    # In doubles, side A is name_a + name_a2 and side B is name_b + name_b2.
    name_a: Mapped[str] = mapped_column(String(60), default="")
    name_a2: Mapped[str] = mapped_column(String(60), default="", server_default="")
    score_a: Mapped[str] = mapped_column(String(10), default="")
    name_b: Mapped[str] = mapped_column(String(60), default="")
    name_b2: Mapped[str] = mapped_column(String(60), default="", server_default="")
    score_b: Mapped[str] = mapped_column(String(10), default="")

    competition: Mapped[Competition] = relationship(back_populates="matches")
