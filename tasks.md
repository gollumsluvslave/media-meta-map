# Execution Tasks: Media Meta Map (MMM)

## Active Milestone: Milestone 1 — `.nfo` ingest → SQLite → regen (Python)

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
- [ ] Optional: Neo4j Desktop at `bolt://localhost:7687` (unused until T22).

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

Movie parse is the stopping point. `src/mmm/nfo/parse.py` has `NfoParseError`, `parse_unique_ids`, `parse_genres`, `parse_credits`, and `parse_movie_element`. Imports: `Credit, NfoRecord, NfoType, UniqueId`. Preserve all of these in T10. Do not add `parse_tvshow_element` yet.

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
- any other root including tvshow -> NfoParseError
- no file IO
Do not add parse_tvshow_element yet.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_parse_nfo.py` (empty)

**Prompt B:**

```
The file tests/test_parse_nfo.py is already in this chat. One python code block only.
pytest. from mmm.nfo.parse import parse_nfo_bytes, NfoParseError. Never from src.mmm...
Tests: valid movie bytes Example Harbor; truncated b"<movie><title>" raises NfoParseError; tvshow bytes raise NfoParseError (tvshow dispatch is T19).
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
- nfo_item(item_key TEXT PRIMARY KEY, nfo_type TEXT NOT NULL, title TEXT NOT NULL, year INTEGER, plot TEXT)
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
- INSERT OR REPLACE nfo_item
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
Add load_nfo(conn: sqlite3.Connection, item_key: str) -> NfoRecord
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

### T15 — `render_nfo`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_render.py`
- **Depends on:** T4

**Zed Context A:** attach `src/mmm/nfo/render.py` (empty)

**Prompt A:**

```
The file src/mmm/nfo/render.py is already in this chat (empty). One python code block only. No tests.

from mmm.nfo.model import NfoRecord, NfoType
def render_nfo(record: NfoRecord) -> str:
- if record.nfo_type is NfoType.tvshow: raise ValueError (tvshow render is T20)
- root movie; two-space indent; trailing newline
- child order: title; year only if not None; plot only if not None; each uniqueid type attr and default="true" only when is_default; each genre; credits in list order: actor with name and role element only if role is not None; director as text; writer as <credits> text
```

**Zed Context B:** attach `tests/test_render.py` (empty)

**Prompt B:**

```
The file tests/test_render.py is already in this chat. One python code block only.
pytest, pytest.raises. from mmm.nfo.render import render_nfo. from mmm.nfo.model import NfoRecord, NfoType, UniqueId, Credit. Never from src.mmm...
Tests: exact XML string for full Example Harbor movie; title-only omits year/plot/ids/genres/credits; tvshow record raises ValueError. Put expected XML in a triple-quoted string.
```

---

### T16 — `canonical_nfo` and `records_differ`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_compare.py`
- **Depends on:** T10

**Zed Context A:** attach `src/mmm/nfo/compare.py` (empty)

**Prompt A:**

```
The file src/mmm/nfo/compare.py is already in this chat (empty). One python code block only. No tests.

from mmm.nfo.model import NfoRecord
def canonical_nfo(record: NfoRecord) -> dict: keys nfo_type, title, year, plot, unique_ids, genres, credits (lists of comparable tuples).
def records_differ(left: NfoRecord, right: NfoRecord) -> list[str]: [] if canonical dicts match else sorted top-level keys that differ.
```

**Zed Context B:** attach `tests/test_compare.py` (empty)

**Prompt B:**

```
The file tests/test_compare.py is already in this chat. One python code block only.
pytest. from mmm.nfo.compare import canonical_nfo, records_differ. from mmm.nfo.parse import parse_nfo_bytes. from mmm.nfo.model import NfoRecord, NfoType. Never from src.mmm...
Tests: two equal NfoRecord -> []. Pretty movie XML vs single-line XML with type/default attribute order swapped, both Example Harbor, parse_nfo_bytes both, records_differ []. XML that drops a genre differs including "genres".
```

---

### T17 — Movie roundtrip gate

Three files, three Zed turns. No `src/` edits.

- **Verification (after all three):** `.venv\Scripts\python -m pytest tests/test_roundtrip_movie.py`
- **Depends on:** T14, T15, T16

**Zed Context A:** attach `tests/fixtures/nfo/movie_minimal.nfo`

**Prompt A:**

```
The file tests/fixtures/nfo/movie_minimal.nfo is already in this chat. Output one fence containing only this XML, no JSON, no python:
<movie>
  <title>Example Harbor</title>
</movie>
```

**Zed Context B:** attach `tests/fixtures/nfo/movie_full.nfo`

**Prompt B:**

```
The file tests/fixtures/nfo/movie_full.nfo is already in this chat. Output one fence containing only XML, no JSON.
movie Example Harbor, year 1999, one-sentence fictional plot, uniqueid imdb tt0000001 default true, uniqueid tmdb 42, genres Drama and Comedy, actor Ada Example role Captain, director Lee Example, credits Sam Example.
```

**Zed Context C:** attach `tests/test_roundtrip_movie.py` (empty)

**Prompt C:**

```
The file tests/test_roundtrip_movie.py is already in this chat. One python code block only.
pytest, tmp_path, pathlib Path. from mmm.nfo.parse import parse_nfo_bytes. from mmm.store.sqlite import connect_sqlite, ensure_schema, upsert_nfo, load_nfo. from mmm.nfo.render import render_nfo. from mmm.nfo.compare import records_differ. Never from src.mmm...
For tests/fixtures/nfo/movie_minimal.nfo and movie_full.nfo: parse bytes, connect_sqlite(tmp_path/"nfo.db"), ensure_schema, upsert_nfo, load_nfo, render_nfo, parse render, assert records_differ(original, again) == [].
Do not write C:\media-meta-map.
```

---

### T18 — `parse_tvshow_element`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_tvshow.py`
- **Depends on:** T17

**Zed Context A:** attach `src/mmm/nfo/parse.py`

**Prompt A:**

```
The file src/mmm/nfo/parse.py is already in this chat. One python code block: the complete file.

Preserve NfoParseError, parse_unique_ids, parse_genres, parse_credits, parse_movie_element, parse_nfo_bytes (tvshow bytes still NfoParseError until T19).
Add parse_tvshow_element(element: Element) -> NfoRecord: same field rules as parse_movie_element, root must be tvshow else NfoParseError, nfo_type NfoType.tvshow.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_parse_tvshow.py` (empty)

**Prompt B:**

```
The file tests/test_parse_tvshow.py is already in this chat. One python code block only.
pytest, pytest.raises. from xml.etree.ElementTree import fromstring. from mmm.nfo.parse import parse_tvshow_element, NfoParseError. Never from src.mmm...
Tests: tvshow Example Harbor with default imdb tt0000001; movie root raises NfoParseError.
```

---

### T19 — Dispatch `tvshow` in `parse_nfo_bytes`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_nfo.py tests/test_parse_tvshow.py`
- **Depends on:** T18

**Zed Context A:** attach `src/mmm/nfo/parse.py`

**Prompt A:**

```
The file src/mmm/nfo/parse.py is already in this chat. One python code block: the complete file.

Preserve every existing helper including parse_tvshow_element.
Change parse_nfo_bytes only: root tvshow -> parse_tvshow_element. Other non-movie roots still NfoParseError.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_parse_nfo.py`

**Prompt B:**

```
The file tests/test_parse_nfo.py is already in this chat. One python code block: the complete file.
Keep truncated XML and unknown-root failures. Remove the test that tvshow bytes raise. Add test_parse_nfo_bytes_tvshow for Example Harbor tvshow.
pytest. from mmm.nfo.parse import parse_nfo_bytes, NfoParseError. Never from src.mmm...
```

---

### T20 — Render `tvshow`

- **Verification:** `.venv\Scripts\python -m pytest tests/test_render.py`
- **Depends on:** T19

**Zed Context A:** attach `src/mmm/nfo/render.py`

**Prompt A:**

```
The file src/mmm/nfo/render.py is already in this chat. One python code block: the complete file.
Remove the ValueError for tvshow. Use root tag tvshow when nfo_type is tvshow. Same child order as movie. Movie output unchanged.
No JSON or tool calls.
```

**Zed Context B:** attach `tests/test_render.py`

**Prompt B:**

```
The file tests/test_render.py is already in this chat. One python code block: the complete file.
Keep movie tests. Replace the tvshow ValueError test with an exact-string tvshow Example Harbor render test.
pytest. from mmm.nfo.render import render_nfo. from mmm.nfo.model import ... Never from src.mmm...
```

---

### T21 — Tvshow roundtrip gate

- **Verification:** `.venv\Scripts\python -m pytest tests/test_roundtrip_tvshow.py tests/test_roundtrip_movie.py`
- **Depends on:** T20

**Zed Context A:** attach `tests/fixtures/nfo/tvshow_full.nfo`

**Prompt A:**

```
The file tests/fixtures/nfo/tvshow_full.nfo is already in this chat. Output one XML fence only.
tvshow Example Harbor, year 1999, fictional plot, default imdb tt0000001, genre Drama, actor Ada Example.
```

**Zed Context B:** attach `tests/test_roundtrip_tvshow.py` (empty)

**Prompt B:**

```
The file tests/test_roundtrip_tvshow.py is already in this chat. One python code block only.
Same roundtrip as the movie tests for tests/fixtures/nfo/tvshow_full.nfo. nfo_type tvshow. pytest, tmp_path. from mmm... never from src.mmm... Do not write C:\media-meta-map.
```

---

### T22 — Optional `project_nfo`

Do not start until T21 is green. Skip if Neo4j is not running.

- **Verification:** `.venv\Scripts\python -m pytest tests/test_neo4j_project.py` (skip is a pass)
- **Depends on:** T21

**Zed Context A:** attach `src/mmm/store/neo4j.py` (empty)

**Prompt A:**

```
The file src/mmm/store/neo4j.py is already in this chat (empty). One python code block only.
from mmm.nfo.model import NfoRecord, item_key
def project_nfo(session, record: NfoRecord) -> None:
MERGE (:NfoItem {item_key}) set nfo_type, title, year, plot.
MERGE (:ExternalId {id_type, id_value}) and MERGE (item)-[:HAS_ID {is_default}]->(ext).
No credit nodes. No passwords in this file.
```

**Zed Context B:** attach `tests/test_neo4j_project.py` (empty)

**Prompt B:**

```
The file tests/test_neo4j_project.py is already in this chat. One python code block only.
pytest.skip unless MMM_NEO4J_URI, MMM_NEO4J_USER, and MMM_NEO4J_PASSWORD are all set. Never put a password in the file. from mmm.store.neo4j import project_nfo. Never from src.mmm...
```

**Zed Context C (optional):** attach `pyproject.toml` and ask only to add `dependencies = ["neo4j"]` under `[project]` if missing. One file, one python-or-toml fence. Then `.venv\Scripts\python -m pip install -e ".[dev]"`.

---

## Queued (not active)

- **`episodedetails` parse / render / roundtrip**
- **Milestone 2:** entity resolution into `mmm_core.db`
- **Milestone 3:** Go content scanner
- **Milestone 4:** Neo4j promotion on `CMP-03`
