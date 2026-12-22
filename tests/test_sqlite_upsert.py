from mmm.nfo.model import NfoRecord, NfoType, UniqueId, item_key
from mmm.store.sqlite import connect_sqlite, ensure_schema, upsert_nfo


def test_upsert_nfo(tmp_path):
    conn = connect_sqlite(tmp_path / "nfo.db")
    ensure_schema(conn)

    initial_record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=2020,
        releasedate="2020-01-01",
        plot="Initial plot",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True)
        ],
        genres=["Drama", "Adventure"],
    )
    key = upsert_nfo(conn, initial_record)
    assert key == item_key(initial_record) == "imdb:tt0000001"

    cursor = conn.cursor()
    cursor.execute(
        "SELECT plot FROM nfo_item WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == "Initial plot"
    cursor.execute(
        "SELECT COUNT(*) FROM nfo_item WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == 1
    cursor.execute(
        "SELECT COUNT(*) FROM nfo_genre WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == 2

    updated_record = NfoRecord(
        nfo_type=NfoType.movie,
        title="Example Harbor",
        year=2020,
        releasedate="2020-01-01",
        plot="Updated plot",
        unique_ids=[
            UniqueId(id_type="imdb", id_value="tt0000001", is_default=True)
        ],
        genres=["Drama"],
    )
    assert upsert_nfo(conn, updated_record) == key

    cursor.execute(
        "SELECT COUNT(*) FROM nfo_item WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == 1
    cursor.execute(
        "SELECT plot FROM nfo_item WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == "Updated plot"
    cursor.execute(
        "SELECT COUNT(*) FROM nfo_genre WHERE item_key = ?",
        (key,),
    )
    assert cursor.fetchone()[0] == 1
    conn.close()
