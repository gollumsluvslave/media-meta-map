from pathlib import Path

from mmm.store.sqlite import connect_sqlite


def test_connect_sqlite(tmp_path: Path):
    db_path = tmp_path / "nfo.db"
    connection = connect_sqlite(db_path)

    cursor = connection.cursor()

    cursor.execute("PRAGMA journal_mode;")
    journal_mode = cursor.fetchone()[0]
    assert journal_mode == "wal", f"Expected journal_mode to be 'wal', got {journal_mode}"

    cursor.execute("PRAGMA foreign_keys;")
    foreign_keys = cursor.fetchone()[0]
    assert foreign_keys == 1, f"Expected foreign_keys to be 1, got {foreign_keys}"

    cursor.execute("PRAGMA busy_timeout;")
    busy_timeout = cursor.fetchone()[0]
    assert busy_timeout == 5000, f"Expected busy_timeout to be 5000, got {busy_timeout}"

    connection.close()
