from pathlib import Path

from mmm.nfo.compare import records_differ
from mmm.nfo.parse import parse_nfo_bytes
from mmm.nfo.render import render_nfo
from mmm.store.sqlite import connect_sqlite, ensure_schema, load_nfo, upsert_nfo

_FIXTURES = Path(__file__).parent / "fixtures" / "nfo"


def _roundtrip(conn, fixture_name: str) -> None:
    original = parse_nfo_bytes((_FIXTURES / fixture_name).read_bytes())
    key = upsert_nfo(conn, original)
    loaded = load_nfo(conn, key)
    xml = render_nfo(loaded)
    again = parse_nfo_bytes(xml.encode("utf-8"))
    assert records_differ(original, again) == []


def test_roundtrip_movie_minimal(tmp_path):
    conn = connect_sqlite(tmp_path / "nfo.db")
    ensure_schema(conn)
    _roundtrip(conn, "movie_minimal.nfo")
    conn.close()


def test_roundtrip_movie_full(tmp_path):
    conn = connect_sqlite(tmp_path / "nfo.db")
    ensure_schema(conn)
    _roundtrip(conn, "movie_full.nfo")
    conn.close()
