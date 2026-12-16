# tests/test_model.py
from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId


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
