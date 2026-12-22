import pytest

from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId, item_key
from mmm.store.sqlite import connect_sqlite, ensure_schema, load_nfo, upsert_nfo


def test_load_nfo_roundtrip(tmp_path):
    conn = connect_sqlite(tmp_path / "nfo.db")
    ensure_schema(conn)

    movie = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=1999,
        releasedate="1999-07-01",
        plot="A fictional harbor story.",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True),
            UniqueId(id_type="tmdb", id_value="42"),
        ],
        genres=["Drama", "Comedy"],
        credits=[
            Credit(credit_type="actor", name="Ada Example", role="Captain"),
            Credit(credit_type="director", name="Lee Example"),
            Credit(credit_type="writer", name="Sam Example"),
        ],
    )
    key = upsert_nfo(conn, movie)
    assert key == item_key(movie) == "imdb:tt0000001"

    loaded = load_nfo(conn, key)
    assert loaded.nfo_type == movie.nfo_type
    assert loaded.title == movie.title
    assert loaded.year == movie.year
    assert loaded.releasedate == movie.releasedate
    assert loaded.plot == movie.plot
    assert loaded.unique_ids == movie.unique_ids
    assert loaded.genres == movie.genres
    assert loaded.credits == movie.credits
    conn.close()


def test_load_nfo_missing_key(tmp_path):
    conn = connect_sqlite(tmp_path / "nfo.db")
    ensure_schema(conn)
    with pytest.raises(KeyError):
        load_nfo(conn, "imdb:does-not-exist")
    conn.close()
