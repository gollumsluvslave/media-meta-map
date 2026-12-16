# tests/test_model.py
from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId, item_key


def test_build_nfo_record():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        plot="A fictional story about a harbor town.",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
            UniqueId(id_type="tmdb", id_value="42")
        ],
        genres=["Drama", "Comedy"],
        credits=[
            Credit(credit_type="actor", name="Ada Example", role="Captain"),
            Credit(credit_type="director", name="Lee Example"),
            Credit(credit_type="writer", name="Sam Example")
        ]
    )

    assert record.nfo_type == NfoType.movie
    assert record.title == "Example Harbor"
    assert record.year == 1999
    assert record.plot == "A fictional story about a harbor town."
    assert record.unique_ids == [
        UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
        UniqueId(id_type="tmdb", id_value="42")
    ]
    assert record.genres == ["Drama", "Comedy"]
    assert record.credits == [
        Credit(credit_type="actor", name="Ada Example", role="Captain"),
        Credit(credit_type="director", name="Lee Example"),
        Credit(credit_type="writer", name="Sam Example")
    ]

def test_item_key_default_id_wins():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        unique_ids=[
            UniqueId(id_type="tmdb", id_value="42", is_default=False),
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True)
        ]
    )
    assert item_key(record) == "imdb:tt0000001"

def test_item_key_first_id_when_none_default():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        unique_ids=[
            UniqueId(id_type="tmdb", id_value="42", is_default=False)
        ]
    )
    assert item_key(record) == "tmdb:42"

def test_item_key_fallback_with_year():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        unique_ids=[]
    )
    assert item_key(record) == "movie|Example Harbor|1999"

def test_item_key_fallback_no_year():
    record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=None,
        unique_ids=[]
    )
    assert item_key(record) == "movie|Example Harbor|"
