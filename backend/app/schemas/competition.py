from datetime import UTC, datetime
from typing import Annotated

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

MIN_SIZE = 2
MAX_SIZE = 64

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, max_length=60)]
Score = Annotated[str, StringConstraints(strip_whitespace=True, max_length=10)]
# SQLite returns naive datetimes; they are stored in UTC.
UtcDatetime = Annotated[
    datetime, AfterValidator(lambda d: d if d.tzinfo else d.replace(tzinfo=UTC))
]
Passphrase = Annotated[str, StringConstraints(min_length=4, max_length=100)]
Rules = Annotated[str, StringConstraints(strip_whitespace=True, max_length=10_000)]


def _power_of_two(size: int) -> int:
    if size < MIN_SIZE or size > MAX_SIZE or size & (size - 1):
        raise ValueError(f"must be a power of two between {MIN_SIZE} and {MAX_SIZE}")
    return size


class CompetitionCreate(BaseModel):
    title: Title
    size: Annotated[int, AfterValidator(_power_of_two)] = Field(
        description="Number of participants: 2, 4, 8, 16, 32 or 64"
    )
    passphrase: Passphrase
    doubles: bool = Field(default=False, description="Pairs (2 vs 2) instead of players")
    rules: Rules = Field(default="", description="Markdown")


class CompetitionUpdate(BaseModel):
    title: Title | None = None
    rules: Rules | None = None
    champion: Name | None = None
    champion2: Name | None = None


class MatchUpdate(BaseModel):
    name_a: Name | None = None
    name_a2: Name | None = None
    score_a: Score | None = None
    name_b: Name | None = None
    name_b2: Name | None = None
    score_b: Score | None = None


class Unlock(BaseModel):
    passphrase: str


class MatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    round: int
    position: int
    name_a: str
    name_a2: str
    score_a: str
    name_b: str
    name_b2: str
    score_b: str


class CompetitionSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    public_id: str
    title: str
    size: int
    doubles: bool
    champion: str
    champion2: str
    created_at: UtcDatetime
    updated_at: UtcDatetime


class CompetitionDetail(CompetitionSummary):
    rules: str
    matches: list[MatchOut]


class AdminLogin(BaseModel):
    password: str


class AdminStatus(BaseModel):
    enabled: bool
