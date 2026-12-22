import sqlite3
from pathlib import Path

from mmm.nfo.model import Credit, NfoRecord, NfoType, UniqueId, item_key


def connect_sqlite(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA journal_mode=WAL;")
    connection.execute("PRAGMA foreign_keys=ON;")
    connection.execute("PRAGMA busy_timeout=5000;")
    return connection


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS nfo_item (
            item_key TEXT PRIMARY KEY,
            nfo_type TEXT NOT NULL,
            title TEXT NOT NULL,
            year INTEGER,
            releasedate TEXT,
            plot TEXT
        );
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS nfo_unique_id (
            item_key TEXT,
            position INTEGER,
            id_type TEXT,
            id_value TEXT,
            is_default INTEGER NOT NULL,
            PRIMARY KEY(item_key, position),
            FOREIGN KEY(item_key) REFERENCES nfo_item(item_key) ON DELETE CASCADE
        );
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS nfo_genre (
            item_key TEXT,
            position INTEGER,
            genre TEXT,
            PRIMARY KEY(item_key, position),
            FOREIGN KEY(item_key) REFERENCES nfo_item(item_key) ON DELETE CASCADE
        );
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS nfo_credit (
            item_key TEXT,
            position INTEGER,
            credit_type TEXT,
            name TEXT,
            role TEXT,
            PRIMARY KEY(item_key, position),
            FOREIGN KEY(item_key) REFERENCES nfo_item(item_key) ON DELETE CASCADE
        );
    """)


def upsert_nfo(conn: sqlite3.Connection, record: NfoRecord) -> str:
    key = item_key(record)
    with conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO nfo_item (
                item_key, nfo_type, title, year, releasedate, plot
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                key,
                record.nfo_type.value,
                record.title,
                record.year,
                record.releasedate,
                record.plot,
            ),
        )
        conn.execute("DELETE FROM nfo_unique_id WHERE item_key = ?", (key,))
        conn.execute("DELETE FROM nfo_genre WHERE item_key = ?", (key,))
        conn.execute("DELETE FROM nfo_credit WHERE item_key = ?", (key,))
        for pos, unique_id in enumerate(record.unique_ids):
            conn.execute(
                """
                INSERT INTO nfo_unique_id (item_key, position, id_type, id_value, is_default)
                VALUES (?, ?, ?, ?, ?)
                """,
                (key, pos, unique_id.id_type, unique_id.id_value, int(unique_id.is_default)),
            )
        for pos, genre in enumerate(record.genres):
            conn.execute(
                """
                INSERT INTO nfo_genre (item_key, position, genre)
                VALUES (?, ?, ?)
                """,
                (key, pos, genre),
            )
        for pos, credit in enumerate(record.credits):
            conn.execute(
                """
                INSERT INTO nfo_credit (item_key, position, credit_type, name, role)
                VALUES (?, ?, ?, ?, ?)
                """,
                (key, pos, credit.credit_type, credit.name, credit.role),
            )
    return key


def load_nfo(conn: sqlite3.Connection, key: str) -> NfoRecord:
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT nfo_type, title, year, releasedate, plot
        FROM nfo_item
        WHERE item_key = ?
        """,
        (key,),
    )
    item_data = cursor.fetchone()
    if not item_data:
        raise KeyError(f"No nfo_item found for item_key: {key}")

    cursor.execute(
        """
        SELECT id_type, id_value, is_default
        FROM nfo_unique_id
        WHERE item_key = ?
        ORDER BY position
        """,
        (key,),
    )
    unique_ids = [
        UniqueId(id_type=row[0], id_value=row[1], is_default=bool(row[2]))
        for row in cursor.fetchall()
    ]

    cursor.execute(
        """
        SELECT genre
        FROM nfo_genre
        WHERE item_key = ?
        ORDER BY position
        """,
        (key,),
    )
    genres = [row[0] for row in cursor.fetchall()]

    cursor.execute(
        """
        SELECT credit_type, name, role
        FROM nfo_credit
        WHERE item_key = ?
        ORDER BY position
        """,
        (key,),
    )
    credits = [
        Credit(credit_type=row[0], name=row[1], role=row[2])
        for row in cursor.fetchall()
    ]

    return NfoRecord(
        nfo_type=NfoType(item_data[0]),
        title=item_data[1],
        year=item_data[2],
        releasedate=item_data[3],
        plot=item_data[4],
        unique_ids=unique_ids,
        genres=genres,
        credits=credits,
    )
