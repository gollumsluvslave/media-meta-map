from mmm.store.sqlite import connect_sqlite, ensure_schema


def test_ensure_schema(tmp_path):
    db_path = tmp_path / "nfo.db"
    conn = connect_sqlite(db_path)
    ensure_schema(conn)
    ensure_schema(conn)
    conn.close()

    with connect_sqlite(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()

    assert set(table[0] for table in tables) == {"nfo_item", "nfo_unique_id", "nfo_genre", "nfo_credit"}
