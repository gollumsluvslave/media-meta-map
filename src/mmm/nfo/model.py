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
    releasedate: str | None = None
    plot: str | None = None
    unique_ids: list[UniqueId] = field(default_factory=list)
    genres: list[str] = field(default_factory=list)
    credits: list[Credit] = field(default_factory=list)


def item_key(record: NfoRecord) -> str:
    for id in record.unique_ids:
        if id.is_default:
            return f"{id.id_type}:{id.id_value}"
    if record.unique_ids:
        return f"{record.unique_ids[0].id_type}:{record.unique_ids[0].id_value}"
    return f"{record.nfo_type.value}|{record.title}|{record.year if record.year is not None else ''}"
