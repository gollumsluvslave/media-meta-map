# Execution Tasks: Media Meta Map (MMM)

## Milestone 1 — complete (movie `.nfo` sidecar roundtrip)

`43 passed, 1 skipped` (`test_neo4j_project` skips without bolt env). T0–T17 and T22 are done. TV nfo and domain `Movie` remain queued.

### How this loop works now

Qwen in Zed **cannot** read files from disk. For every prompt:

1. **Zed Context:** attach (or paste) the **one** target file into the Zed chat first.
2. Paste **one** Qwen prompt (Prompt A **or** Prompt B, not both).
3. Paste the single ```python block it returns over that whole file.
4. Then do the other file the same way. Run pytest only after **both** files for that task are filled.

Cursor scaffolds empty files. Cursor does not implement the functions.

### Shared Qwen rules (also in each prompt)

- Output **one** ```python fence only. Never JSON, never tool-call objects, never diffs, never a second file.
- `pytest` functions (`monkeypatch`, `tmp_path`, `pytest.raises`). No `unittest.TestCase`.
- Package imports: `from mmm...` — never `from src.mmm...`.
- Stdlib only until T22. Fictional strings: `Example Harbor`, `Ada Example`, `Lee Example`, `Sam Example`, `tt0000001`, `42`.
- Tests must not read or write `C:\media-meta-map`.
- Keep each `.py` file under ~200 lines.
- Return the **complete** file, not a patch.

### Human checklist

- [x] Python 3.12+ on `PATH` (`.venv` is Python 3.15).
- [x] `.venv` exists. Do not recreate it.
- [x] Package import works (`src/mmm/__init__.py`).
- [ ] `C:\media-meta-map` exists and is outside Git / Google Drive.
- [ ] Optional: Neo4j Desktop at `bolt://localhost:7687` (T22 skips until this exists).

### Shared contracts

- `item_key`: first `UniqueId` with `is_default` True, else the first id, else `{nfo_type}|{title}|{year or empty}`. Id form is `{id_type}:{id_value}`.
- Child-row order is document order, stored with `position` starting at 0.
- Cosmetic XML is not a difference. A lost `default`, dropped genre, reordered credit, or missing role is a difference.
- Run pytest as `.venv\Scripts\python -m pytest`.

---

## Done

### T0 — `.venv` | T1 — `.gitignore` | T2 — package skeleton | T3 — `resolve_data_dir`

### T4 — Record types — done

`src/mmm/nfo/model.py` has:

- `NfoType(StrEnum)`: `movie`, `tvshow`
- `@dataclass(frozen=True) UniqueId(id_type: str, id_value: str, is_default: bool = False)`
- `@dataclass(frozen=True) Credit(credit_type: str, name: str, role: str | None = None)`
- `@dataclass NfoRecord(nfo_type, title, year: int | None = None, plot: str | None = None, unique_ids / genres / credits with field(default_factory=list))`

`tests/test_model.py` has `test_build_nfo_record`. Leave `src/mmm/nfo/__init__.py` empty. Do not change those type signatures in later tasks.

### T5 — `item_key` — done

Standalone `item_key(record: NfoRecord) -> str` in `src/mmm/nfo/model.py`. Five tests in `tests/test_model.py` passed. Preserve `item_key` as a module function (not a method) in later tasks.

### T6 — `parse_unique_ids` — done

### T7 — `parse_genres` — done

### T8 — `parse_credits` — done

### T9 — `parse_movie_element` — done

Movie parse is the stopping point. `src/mmm/nfo/parse.py` has `NfoParseError`, `parse_unique_ids`, `parse_genres`, `parse_credits`, and `parse_movie_element`. Imports: `Credit, NfoRecord, NfoType, UniqueId`. Preserve all of these in T10. Do not add TV parse. `NfoType.tvshow` may stay on the enum unused.

---

## Next: T10 Prompt A in Zed (when you pick this up)

### T10 — `parse_nfo_bytes`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_nfo.py`
- **Depends on:** T9

**Zed Context A:** attach `src/mmm/nfo/parse.py`

**Prompt A:**

```
The file src/mmm/nfo/parse.py is already in this chat. One python code block: the complete file.

Preserve NfoParseError, parse_unique_ids, parse_genres, parse_credits, parse_movie_element.
Add parse_nfo_bytes(data: bytes) -> NfoRecord:
- UTF-8; ElementTree parse failures raise NfoParseError
- root movie -> parse_movie_element
- any other root including tvshow -> NfoParseError (TV NFO is out of scope for this spike)
- no file IO
Do not add parse_tvshow_element.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_parse_nfo.py` (empty)

**Prompt B:**

```
The file tests/test_parse_nfo.py is already in this chat. One python code block only.
pytest. from mmm.nfo.parse import parse_nfo_bytes, NfoParseError. Never from src.mmm...
Tests: valid movie bytes Example Harbor; truncated b"<movie><title>" raises NfoParseError; tvshow bytes raise NfoParseError (TV NFO is out of scope for this spike).
```

---

### T11 — `connect_sqlite`

- **Leave** `src/mmm/store/__init__.py` empty
- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_connect.py`
- **Depends on:** T2

**Zed Context A:** attach `src/mmm/store/sqlite.py` (empty)

**Prompt A:**

```
The file src/mmm/store/sqlite.py is already in this chat (empty). One python code block only. No tests.

from pathlib import Path
import sqlite3

def connect_sqlite(path: Path) -> sqlite3.Connection:
- sqlite3.connect(path)
- do not create parent directories
- execute PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=5000
Do not add ensure_schema yet.
```

**Zed Context B:** attach `tests/test_sqlite_connect.py` (empty)

**Prompt B:**

```
The file tests/test_sqlite_connect.py is already in this chat. One python code block only.
pytest, tmp_path. from mmm.store.sqlite import connect_sqlite. Never from src.mmm...
Open tmp_path / "nfo.db". Assert PRAGMA journal_mode is wal, foreign_keys is 1, busy_timeout is 5000.
```

---

### T12 — `ensure_schema`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_schema.py`
- **Depends on:** T11

**Zed Context A:** attach `src/mmm/store/sqlite.py`

**Prompt A:**

```
The file src/mmm/store/sqlite.py is already in this chat. One python code block: the complete file.

Preserve connect_sqlite(path: Path) -> sqlite3.Connection and the three PRAGMAs.
Add ensure_schema(conn: sqlite3.Connection) -> None, CREATE TABLE IF NOT EXISTS:
- nfo_item(item_key TEXT PRIMARY KEY, nfo_type TEXT NOT NULL, title TEXT NOT NULL, year INTEGER, releasedate TEXT, plot TEXT)
- nfo_unique_id(item_key TEXT, position INTEGER, id_type TEXT, id_value TEXT, is_default INTEGER NOT NULL, PRIMARY KEY(item_key, position), FOREIGN KEY(item_key) REFERENCES nfo_item(item_key) ON DELETE CASCADE)
- nfo_genre(item_key TEXT, position INTEGER, genre TEXT, same PK/FK)
- nfo_credit(item_key TEXT, position INTEGER, credit_type TEXT, name TEXT, role TEXT, same PK/FK)
Do not add upsert_nfo yet.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_sqlite_schema.py` (empty)

**Prompt B:**

```
The file tests/test_sqlite_schema.py is already in this chat. One python code block only.
pytest, tmp_path. from mmm.store.sqlite import connect_sqlite, ensure_schema. Never from src.mmm...
connect tmp_path/"nfo.db", call ensure_schema twice, sqlite_master contains nfo_item, nfo_unique_id, nfo_genre, nfo_credit.
```

---

### T13 — `upsert_nfo`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_upsert.py`
- **Depends on:** T5, T12

**Zed Context A:** attach `src/mmm/store/sqlite.py`

**Prompt A:**

```
The file src/mmm/store/sqlite.py is already in this chat. One python code block: the complete file.

Preserve connect_sqlite and ensure_schema.
from mmm.nfo.model import NfoRecord, item_key
Add upsert_nfo(conn: sqlite3.Connection, record: NfoRecord) -> str
- one transaction
- return item_key(record)
- INSERT OR REPLACE nfo_item including releasedate (TEXT, nullable)
- DELETE child rows for that key then INSERT unique_ids, genres, credits with position starting at 0
- is_default stored as 0 or 1
Do not add load_nfo yet.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_sqlite_upsert.py` (empty)

**Prompt B:**

```
The file tests/test_sqlite_upsert.py is already in this chat. One python code block only.
pytest, tmp_path. from mmm.store.sqlite import connect_sqlite, ensure_schema, upsert_nfo. from mmm.nfo.model import NfoRecord, NfoType, UniqueId. Never from src.mmm...
Build movie Example Harbor, upsert, then upsert again with a new plot and one fewer genre. Query SQL directly (no load_nfo). Assert one nfo_item row, updated plot, new genre count.
```

---

### T14 — `load_nfo`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_load.py`
- **Depends on:** T13

**Zed Context A:** attach `src/mmm/store/sqlite.py`

**Prompt A:**

```
The file src/mmm/store/sqlite.py is already in this chat. One python code block: the complete file.

Preserve connect_sqlite, ensure_schema, upsert_nfo.
upsert_nfo must keep using the module function item_key(record) from mmm.nfo.model — NfoRecord has no item_key field.
Add load_nfo(conn: sqlite3.Connection, key: str) -> NfoRecord
- key is the string returned by item_key(record), e.g. "imdb:tt0000001". Never pass a UniqueId object.
- KeyError if nfo_item missing
- rebuild unique_ids, genres, credits ORDER BY position
- is_default True iff stored 1
- nfo_type via NfoType(...)
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_sqlite_load.py` (empty)

**Prompt B:**

```
The file tests/test_sqlite_load.py is already in this chat. One python code block only.
pytest, tmp_path, pytest.raises. from mmm.store.sqlite import connect_sqlite, ensure_schema, upsert_nfo, load_nfo. from mmm.nfo.model import NfoRecord, NfoType, UniqueId, Credit, item_key. Never from src.mmm...
Upsert a full Example Harbor movie then load and compare fields. Missing key raises KeyError.
```

---

### T15 — `render_nfo` — done

`render_nfo` uses xml.etree.ElementTree (not string concat). Writer tag is `<credits>`. Preserve that in later tasks.

---

### T16 — `canonical_nfo` and `records_differ` — done

Dict compare on NfoRecord fields; pretty vs attribute-order XML is equal; dropped genre differs on `genres`.

---

### T17 — Movie roundtrip gate — done

Cursor wrote `movie_full.nfo` and `tests/test_roundtrip_movie.py`. Parse → SQLite tmp → load → render → parse; `records_differ == []` for minimal and full.

---

### T22 — Optional `project_nfo` — done (skipped without Neo4j)

`project_nfo` exists. `tests/test_neo4j_project.py` skips unless `MMM_NEO4J_URI`, `MMM_NEO4J_USER`, and `MMM_NEO4J_PASSWORD` are set. Skip is a pass for this spike. Regen still reads SQLite only. `(:NfoItem)` is a sidecar copy, not domain `(:Movie)`.

When Neo4j is stood up later: pass properties as Cypher parameters (do not f-string title/plot into the query), and use Example Harbor fixtures not live titles.

---

## Queued (not active)

- **`<tvshow>` parse / render / roundtrip** (parked; movie roundtrip is the M1 spike)
- **`episodedetails` parse / render / roundtrip**
- **Milestone 2:** entity resolution into `mmm_core.db`
- **Milestone 3:** Go content scanner
- **Milestone 4:** Neo4j promotion on `CMP-03`
