# src/mmm/nfo/model.py
from dataclasses import dataclass, field
from enum import StrEnum


class NfoType(StrEnum):
    movie = 'movie'
    tvshow = 'tvshow'

@dataclass(frozen=True)
class UniqueId:
    id_type: str
    id_value: str
    is_default: bool = False

@dataclass(frozen=True)
class Credit:
    credit_type: str
    name: str
    role: str | None = None

@dataclass
class NfoRecord:
    nfo_type: NfoType
    title: str
    year: int | None = None
    plot: str | None = None
    unique_ids: list[UniqueId] = field(default_factory=list)
    genres: list[str] = field(default_factory=list)
    credits: list[Credit] = field(default_factory=list)
