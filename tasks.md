# Execution Tasks: Media Meta Map (MMM)

## Active Milestone: Milestone 1 — `.nfo` ingest → SQLite → regen (Python)

### How this loop works now

1. **Cursor** scaffolds empty files at the exact paths below (already done for T4–T22). Cursor does not implement the functions.
2. **You** copy **one** `Qwen prompt` block into Zed. Qwen has no tool-call chain: it must emit plain `python` fenced blocks only.
3. **You** paste those blocks into the already-created files, then run the task’s verification command.

Do not start the next task until that command passes.

### Shared Qwen rules (also repeated in each prompt)

- Output **only** markdown with ```python path/to/file.py fences. Never JSON, never tool-call objects, never XML wrappers.
- `pytest` functions (`monkeypatch`, `tmp_path`, `pytest.raises`). No `unittest.TestCase`.
- Package imports: `from mmm...` — never `from src.mmm...`.
- Stdlib only until T22. Fictional strings: title `Example Harbor`; people `Ada Example`, `Lee Example`, `Sam Example`; ids `tt0000001`, `42`.
- Tests must not read or write `C:\media-meta-map`.
- Keep each `.py` file under ~200 lines.
- Files already exist and are empty (or will be appended). Replace the whole file contents.

### Human checklist

- [x] Python 3.12+ on `PATH` (`.venv` is Python 3.15).
- [x] `.venv` exists. Do not recreate it.
- [x] Package import works (`src/mmm/__init__.py` — the first Zed pass had `__int__.py`; Cursor renamed it).
- [ ] `C:\media-meta-map` exists and is outside Git / Google Drive.
- [ ] Optional: Neo4j Desktop at `bolt://localhost:7687` (unused until T22).

### Shared contracts

- `item_key`: first `UniqueId` with `is_default` True, else the first id, else `{nfo_type}|{title}|{year or empty}`. Id form is `{id_type}:{id_value}`.
- Child-row order is document order, stored with `position` starting at 0.
- Cosmetic XML (declaration, whitespace, attribute order, omitted empty optionals) is not a difference. A lost `default`, dropped genre, reordered credit, or missing role is a difference.
- Run pytest as `.venv\Scripts\python -m pytest`.

---

## Done

### T0 — Initialise `.venv` — done

### T1 — Ignore the environment — done

`.gitignore` includes `.venv/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `*.egg-info/`, `dist/`, `build/`.

### T2 — Package skeleton — done

`pyproject.toml`, `src/mmm/__init__.py`, `tests/test_import.py`, editable install with `pytest`.

### T3 — `resolve_data_dir` — done

`src/mmm/config.py` and `tests/test_config.py` exist and cover missing/blank env and a non-created path.

---

## Next: paste T4 into Zed

### T4 — Record types

- **Files (already empty):** `src/mmm/nfo/__init__.py`, `src/mmm/nfo/model.py`, `tests/test_model.py`
- **Operation:** types only in `src/mmm/nfo/model.py`. Leave `src/mmm/nfo/__init__.py` empty.
- **Contract:** `NfoType` as `StrEnum` with `movie` and `tvshow`. Frozen `UniqueId(id_type, id_value, is_default=False)`. Frozen `Credit(credit_type, name, role=None)`. Unfrozen `NfoRecord` with `nfo_type`, `title`, `year: int | None`, `plot: str | None`, and lists `unique_ids`, `genres`, `credits` via `field(default_factory=list)`. `credit_type` values used later: `actor`, `director`, `writer`.
- **Warts:** no XML. Do not add `item_key` yet (that is T5).
- **Verification:** `.venv\Scripts\python -m pytest tests/test_model.py`
- **Depends on:** T2.

**Qwen prompt (copy everything in this fence):**

```
You are filling EXISTING empty files. Do not emit JSON, tool calls, XML, or file-creation commands. Output only markdown with python fenced blocks whose info string is the full file path.

Files to fill:
- src/mmm/nfo/model.py
- tests/test_model.py
Leave src/mmm/nfo/__init__.py empty (do not output it).

Rules:
- pytest functions only, never unittest.TestCase.
- Imports: from mmm.nfo.model import ...  never from src.mmm...
- Python 3.12+, stdlib only.
- Do not implement item_key, parse, sqlite, or XML.

Implement in src/mmm/nfo/model.py:
- NfoType(StrEnum) with movie and tvshow
- frozen dataclass UniqueId(id_type: str, id_value: str, is_default: bool = False)
- frozen dataclass Credit(credit_type: str, name: str, role: str | None = None)
- dataclass NfoRecord with nfo_type: NfoType, title: str, year: int | None = None, plot: str | None = None, unique_ids, genres, credits as list fields with field(default_factory=list)

In tests/test_model.py: one test that builds a movie NfoRecord titled Example Harbor, year 1999, plot a short fictional sentence, unique_ids imdb tt0000001 default plus tmdb 42, genres Drama and Comedy, credits actor Ada Example role Captain, director Lee Example, writer Sam Example. Assert every field.

Output two python code blocks only.
```

---

### T5 — `item_key`

- **Files:** `src/mmm/nfo/model.py`, `tests/test_model.py` (append; keep T4 types and T4 test)
- **Operation:** `item_key(record: NfoRecord) -> str`
- **Contract:** default id, else first id, else `{nfo_type}|{title}|{year or empty}`. Id form `{id_type}:{id_value}`.
- **Warts:** default wins over an earlier non-default id; empty year is a trailing `|`.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_model.py`
- **Depends on:** T4.

**Qwen prompt:**

```
You are editing EXISTING files. Do not emit JSON or tool calls. Output only markdown python fences labeled with the full file path. Output the COMPLETE new file contents (not a diff).

Files:
- src/mmm/nfo/model.py
- tests/test_model.py

Keep all T4 types and the T4 construction test. Add item_key(record: NfoRecord) -> str:
- if any UniqueId has is_default True, use the first such id as {id_type}:{id_value}
- else if unique_ids is non-empty, use the first id the same way
- else return f"{record.nfo_type.value}|{record.title}|{record.year if record.year is not None else ''}"

pytest only. from mmm.nfo.model import ... never from src.mmm...
Tests: default id wins over an earlier non-default; first id when none default; title-year fallback movie|Example Harbor|1999; missing year movie|Example Harbor|
Fictional names only. Output two complete python files.
```

---

### T6 — `parse_unique_ids`

- **Files:** `src/mmm/nfo/parse.py`, `tests/test_parse_ids.py`
- **Operation:** `parse_unique_ids(parent: Element) -> list[UniqueId]`
- **Contract:** direct `uniqueid` children, document order. `id_type` = `type` attr. `id_value` = stripped text. Skip missing `type` or blank text. `is_default` True only when `default` is exactly `true`. If several are `true`, only the first stays default.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_ids.py`
- **Depends on:** T4.

**Qwen prompt:**

```
You are filling EXISTING empty files. No JSON, no tool calls. Output python fences labeled with the full path.

Files:
- src/mmm/nfo/parse.py
- tests/test_parse_ids.py

pytest functions, not unittest. from mmm.nfo.parse import parse_unique_ids. from mmm.nfo.model import UniqueId. from xml.etree.ElementTree import fromstring, Element. Never from src.mmm...

parse_unique_ids(parent: Element) -> list[UniqueId]:
- only direct uniqueid children, document order
- id_type from attribute type; skip if type missing
- id_value stripped text; skip if blank
- is_default True only if default attribute == "true"
- if multiple default="true", only the first remains default (later ones False)

XML in tests as strings, no fixture files.
Tests: no uniqueid -> []; tmdb then default imdb tt0000001 then default tvdb 99 -> imdb is the only default; uniqueid without type skipped.
Stdlib only. Output two python files.
```

---

### T7 — `parse_genres`

- **Files:** `src/mmm/nfo/parse.py` (keep T6), `tests/test_parse_genres.py`
- **Operation:** `parse_genres(parent: Element) -> list[str]`
- **Contract:** direct `genre` children, stripped, document order. Skip blanks. Keep duplicates.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_genres.py`
- **Depends on:** T6.

**Qwen prompt:**

```
Edit EXISTING src/mmm/nfo/parse.py. Keep parse_unique_ids. Add parse_genres(parent: Element) -> list[str]: direct genre children, strip, skip blanks, keep duplicates, document order.
Fill tests/test_parse_genres.py: no genres -> []; Drama then blank then Drama -> ["Drama", "Drama"].
No JSON or tool calls. Complete file contents. pytest, from mmm.nfo.parse import parse_genres, never from src.mmm...
Output two python fences: src/mmm/nfo/parse.py and tests/test_parse_genres.py.
```

---

### T8 — `parse_credits`

- **Files:** `src/mmm/nfo/parse.py` (keep T6–T7), `tests/test_parse_credits.py`
- **Operation:** `parse_credits(parent: Element) -> list[Credit]`
- **Contract:** only `actor`, `director`, `credits`. Actor: child `name` required, child `role` optional (blank -> None). `director` text -> credit_type director. `credits` text -> credit_type writer. Skip blank names/text. Ignore other tags. No nested parse inside director/credits.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_credits.py`
- **Depends on:** T7.

**Qwen prompt:**

```
Edit EXISTING src/mmm/nfo/parse.py. Keep parse_unique_ids and parse_genres. Add parse_credits(parent: Element) -> list[Credit] from mmm.nfo.model.
Walk direct children in order. Ignore tags other than actor, director, credits.
actor: name child required (skip if missing/blank); role child optional, blank role is None.
director: stripped text, credit_type "director", skip blank.
credits: stripped text, credit_type "writer", skip blank. Do not parse nested tags inside director or credits.
tests/test_parse_credits.py: one parent with director Lee Example, actor Ada Example role Captain, credits Sam Example, actor without role named Ada Example. Assert order and fields.
No JSON/tool calls. pytest. never from src.mmm... Output complete src/mmm/nfo/parse.py and tests/test_parse_credits.py.
```

---

### T9 — `parse_movie_element`

- **Files:** `src/mmm/nfo/parse.py`, `tests/test_parse_movie.py`
- **Operation:** `class NfoParseError(Exception)` and `parse_movie_element(element: Element) -> NfoRecord`
- **Contract:** root must be `movie`. Title required after strip. Absent year None; present year must int. Absent/blank plot None. Fill lists via T6–T8.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_movie.py`
- **Depends on:** T8.

**Qwen prompt:**

```
Edit EXISTING src/mmm/nfo/parse.py. Keep T6-T8 helpers. Add NfoParseError(Exception) and parse_movie_element(element: Element) -> NfoRecord.
Root tag must be movie else NfoParseError. title required after strip else NfoParseError. year absent -> None; year present must parse as int else NfoParseError. plot absent or blank -> None. unique_ids/genres/credits via existing helpers. nfo_type movie.
tests/test_parse_movie.py: full fictional movie Example Harbor; title-only; missing title raises; year nope raises; tvshow root raises.
No JSON/tool calls. pytest, from mmm... never from src.mmm... Complete files only.
```

---

### T10 — `parse_nfo_bytes`

- **Files:** `src/mmm/nfo/parse.py`, `tests/test_parse_nfo.py`
- **Operation:** `parse_nfo_bytes(data: bytes) -> NfoRecord`
- **Contract:** UTF-8. ElementTree errors -> NfoParseError. Root movie -> parse_movie_element. Any other root including tvshow -> NfoParseError this task. No file IO.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_nfo.py`
- **Depends on:** T9.

**Qwen prompt:**

```
Edit EXISTING src/mmm/nfo/parse.py. Keep all previous functions. Add parse_nfo_bytes(data: bytes) -> NfoRecord.
UTF-8. xml.etree.ElementTree parse failures raise NfoParseError. If root tag is movie, return parse_movie_element. Any other root including tvshow raises NfoParseError. No file IO.
tests/test_parse_nfo.py: valid movie bytes Example Harbor; truncated b"<movie><title>" raises NfoParseError; tvshow bytes raise NfoParseError.
No JSON/tool calls. pytest. from mmm.nfo.parse import ... never from src.mmm... Complete files.
```

---

### T11 — `connect_sqlite`

- **Files:** `src/mmm/store/sqlite.py`, `src/mmm/store/__init__.py` (leave empty), `tests/test_sqlite_connect.py`
- **Operation:** `connect_sqlite(path: Path) -> sqlite3.Connection`
- **Contract:** open path, do not create parents. PRAGMA journal_mode=WAL, foreign_keys=ON, busy_timeout=5000.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_connect.py`
- **Depends on:** T2.

**Qwen prompt:**

```
Fill EXISTING empty src/mmm/store/sqlite.py and tests/test_sqlite_connect.py. Leave src/mmm/store/__init__.py empty (do not output it).
No JSON/tool calls. pytest, from mmm.store.sqlite import connect_sqlite, never from src.mmm...
connect_sqlite(path: Path) -> sqlite3.Connection: sqlite3.connect(path); execute PRAGMA journal_mode=WAL, PRAGMA foreign_keys=ON, PRAGMA busy_timeout=5000; do not mkdir parents.
Test uses tmp_path / "nfo.db". Assert PRAGMA journal_mode is wal, foreign_keys is 1, busy_timeout is 5000.
Complete two python files.
```

---

### T12 — `ensure_schema`

- **Files:** `src/mmm/store/sqlite.py`, `tests/test_sqlite_schema.py`
- **Operation:** `ensure_schema(conn: sqlite3.Connection) -> None`
- **Contract:** idempotent tables `nfo_item`, `nfo_unique_id`, `nfo_genre`, `nfo_credit` with PK/FK as in architecture.md.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_schema.py`
- **Depends on:** T11.

**Qwen prompt:**

```
Edit EXISTING src/mmm/store/sqlite.py. Keep connect_sqlite. Add ensure_schema(conn) -> None, idempotent CREATE TABLE IF NOT EXISTS:
nfo_item(item_key TEXT PRIMARY KEY, nfo_type TEXT NOT NULL, title TEXT NOT NULL, year INTEGER, plot TEXT)
nfo_unique_id(item_key TEXT, position INTEGER, id_type TEXT, id_value TEXT, is_default INTEGER NOT NULL, PRIMARY KEY(item_key, position), FOREIGN KEY(item_key) REFERENCES nfo_item(item_key) ON DELETE CASCADE)
nfo_genre(item_key, position, genre, same PK/FK)
nfo_credit(item_key, position, credit_type, name, role, same PK/FK)
tests/test_sqlite_schema.py: connect tmp_path nfo.db, call ensure_schema twice, sqlite_master contains those four table names.
No JSON/tool calls. pytest. from mmm.store.sqlite import ... never from src.mmm... Complete files.
```

---

### T13 — `upsert_nfo`

- **Files:** `src/mmm/store/sqlite.py`, `tests/test_sqlite_upsert.py`
- **Operation:** `upsert_nfo(conn, record: NfoRecord) -> str`
- **Contract:** one transaction. Return item_key(record). Replace nfo_item. Delete children then insert with position from 0. is_default as 0/1. Do not add load_nfo.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_upsert.py`
- **Depends on:** T5, T12.

**Qwen prompt:**

```
Edit EXISTING src/mmm/store/sqlite.py. Keep connect_sqlite and ensure_schema. Add upsert_nfo(conn, record) -> str using item_key from mmm.nfo.model.
One transaction. INSERT OR REPLACE nfo_item. DELETE child rows for that key then INSERT unique_ids, genres, credits with position starting at 0. is_default stored 0 or 1.
Do not implement load_nfo.
tests/test_sqlite_upsert.py: fictional movie Example Harbor, upsert, then upsert again with new plot and one fewer genre. Query SQL directly. Assert one nfo_item row, updated plot, new genre count.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Complete files.
```

---

### T14 — `load_nfo`

- **Files:** `src/mmm/store/sqlite.py`, `tests/test_sqlite_load.py`
- **Operation:** `load_nfo(conn, item_key: str) -> NfoRecord`
- **Contract:** KeyError if missing. Lists ordered by position. is_default from 1/0.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_sqlite_load.py`
- **Depends on:** T13.

**Qwen prompt:**

```
Edit EXISTING src/mmm/store/sqlite.py. Keep prior functions. Add load_nfo(conn, item_key: str) -> NfoRecord. KeyError if item missing. Rebuild unique_ids, genres, credits ORDER BY position. is_default True iff stored 1. nfo_type from NfoType.
tests/test_sqlite_load.py: upsert then load, compare fields; missing key raises KeyError.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Complete files.
```

---

### T15 — `render_nfo`

- **Files:** `src/mmm/nfo/render.py`, `tests/test_render.py`
- **Operation:** `render_nfo(record: NfoRecord) -> str`
- **Contract:** tvshow raises ValueError this task. Movie UTF-8 XML, two-space indent, trailing newline. Order: title, year if not None, plot if not None, uniqueids, genres, credits (actor name+optional role, director text, credits text for writers). uniqueid default="true" only when default.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_render.py`
- **Depends on:** T4.

**Qwen prompt:**

```
Fill EXISTING empty src/mmm/nfo/render.py and tests/test_render.py.
No JSON/tool calls. pytest. from mmm.nfo.render import render_nfo. from mmm.nfo.model import ... never from src.mmm...
render_nfo(record) -> str. If nfo_type is tvshow raise ValueError. Movie root <movie>. Two-space indent, trailing newline. Child order: title; year only if not None; plot only if not None; each uniqueid with type attr and default="true" only when is_default; each genre; credits in list order: actor with name and role element only if role is not None; director as text; writer as <credits> text.
Tests: exact string for a full Example Harbor movie record; title-only omits year/plot/ids/genres/credits; tvshow record raises ValueError.
Complete two python files. Put the exact expected XML in the test as a triple-quoted string.
```

---

### T16 — `canonical_nfo` and `records_differ`

- **Files:** `src/mmm/nfo/compare.py`, `tests/test_compare.py`
- **Operation:** `canonical_nfo(record) -> dict` and `records_differ(left, right) -> list[str]`
- **Contract:** keys nfo_type, title, year, plot, unique_ids, genres, credits. [] if equal else sorted differing keys.
- **Verification:** `.venv\Scripts\python -m pytest tests/test_compare.py`
- **Depends on:** T10.

**Qwen prompt:**

```
Fill EXISTING empty src/mmm/nfo/compare.py and tests/test_compare.py.
No JSON/tool calls. pytest. from mmm.nfo.compare import canonical_nfo, records_differ. from mmm.nfo.parse import parse_nfo_bytes. never from src.mmm...
canonical_nfo returns dict with keys nfo_type, title, year, plot, unique_ids, genres, credits (lists of tuples or comparable values).
records_differ returns [] if canonical dicts match else sorted list of top-level keys that differ.
Tests: equal records -> []. Pretty XML vs single-line XML with type/default attribute order swapped, both movies Example Harbor, parse_nfo_bytes both, records_differ []. A third XML that drops a genre differs including "genres".
Complete two python files.
```

---

### T17 — Movie roundtrip gate

- **Files:** `tests/fixtures/nfo/movie_full.nfo`, `tests/fixtures/nfo/movie_minimal.nfo`, `tests/test_roundtrip_movie.py`
- **Contract:** no new production functions. Parse → sqlite tmp_path → load → render → parse → records_differ == [].
- **Verification:** `.venv\Scripts\python -m pytest tests/test_roundtrip_movie.py`
- **Depends on:** T14, T15, T16.

**Qwen prompt:**

```
Fill EXISTING empty files only:
- tests/fixtures/nfo/movie_minimal.nfo
- tests/fixtures/nfo/movie_full.nfo
- tests/test_roundtrip_movie.py
No JSON/tool calls. Do not change src/.

movie_minimal.nfo: <movie><title>Example Harbor</title></movie>
movie_full.nfo: movie Example Harbor, year 1999, one-sentence fictional plot, uniqueid imdb tt0000001 default true, uniqueid tmdb 42, genres Drama and Comedy, actor Ada Example role Captain, director Lee Example, credits Sam Example.

test_roundtrip_movie.py: pytest, tmp_path, from mmm... never from src.mmm...
For each fixture: parse_nfo_bytes, connect_sqlite(tmp_path/"nfo.db"), ensure_schema, upsert_nfo, load_nfo, render_nfo, parse render, assert records_differ(original, again) == [].
Do not write C:\media-meta-map.
Output three fences: two labeled as the .nfo paths (xml content is ok inside a fence named with those paths) and tests/test_roundtrip_movie.py as python.
```

---

### T18 — `parse_tvshow_element`

- **Files:** `src/mmm/nfo/parse.py`, `tests/test_parse_tvshow.py`
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_tvshow.py`
- **Depends on:** T17.

**Qwen prompt:**

```
Edit EXISTING src/mmm/nfo/parse.py. Keep movie path. Add parse_tvshow_element: same field rules as parse_movie_element, root must be tvshow else NfoParseError, nfo_type tvshow. Do not yet change parse_nfo_bytes (tvshow bytes still error until T19).
tests/test_parse_tvshow.py: tvshow Example Harbor with default imdb tt0000001; movie root raises NfoParseError.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Complete files.
```

---

### T19 — Dispatch `tvshow` in `parse_nfo_bytes`

- **Files:** `src/mmm/nfo/parse.py`, `tests/test_parse_nfo.py`
- **Verification:** `.venv\Scripts\python -m pytest tests/test_parse_nfo.py tests/test_parse_tvshow.py`
- **Depends on:** T18.

**Qwen prompt:**

```
Edit EXISTING parse_nfo_bytes in src/mmm/nfo/parse.py: root tvshow calls parse_tvshow_element. Other non-movie roots still NfoParseError.
Update tests/test_parse_nfo.py: remove the test that tvshow bytes raise; add test_parse_nfo_bytes_tvshow for Example Harbor tvshow. Keep truncated XML and unknown root failures.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Complete files.
```

---

### T20 — Render `tvshow`

- **Files:** `src/mmm/nfo/render.py`, `tests/test_render.py`
- **Verification:** `.venv\Scripts\python -m pytest tests/test_render.py`
- **Depends on:** T19.

**Qwen prompt:**

```
Edit EXISTING render_nfo. Remove ValueError for tvshow. Use root tag tvshow with the same child order as movie. Movie output unchanged.
Update tests/test_render.py: replace the ValueError test with an exact-string tvshow Example Harbor render test. Keep movie tests.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Complete files.
```

---

### T21 — Tvshow roundtrip gate

- **Files:** `tests/fixtures/nfo/tvshow_full.nfo`, `tests/test_roundtrip_tvshow.py`
- **Verification:** `.venv\Scripts\python -m pytest tests/test_roundtrip_tvshow.py tests/test_roundtrip_movie.py`
- **Depends on:** T20.

**Qwen prompt:**

```
Fill EXISTING empty tests/fixtures/nfo/tvshow_full.nfo and tests/test_roundtrip_tvshow.py. Do not change src/.
tvshow Example Harbor, year 1999, fictional plot, default imdb tt0000001, genre Drama, actor Ada Example.
Same roundtrip as movie tests: parse, sqlite tmp_path, upsert, load, render, parse, records_differ == []. nfo_type tvshow.
No JSON/tool calls. pytest. from mmm... never from src.mmm... Do not write C:\media-meta-map.
```

---

### T22 — Optional `project_nfo`

Do not start until T21 is green. Skip if Neo4j is not running.

- **Files:** `src/mmm/store/neo4j.py`, `tests/test_neo4j_project.py`, plus `pyproject.toml` runtime dep `neo4j`
- **Verification:** `.venv\Scripts\python -m pytest tests/test_neo4j_project.py` (skip is a pass)
- **Depends on:** T21.

**Qwen prompt:**

```
Fill EXISTING src/mmm/store/neo4j.py and tests/test_neo4j_project.py. Also show the exact pyproject.toml [project] dependencies list adding neo4j. No JSON/tool calls.
project_nfo(session, record) -> None. MERGE (:NfoItem {item_key}) set nfo_type, title, year, plot. MERGE (:ExternalId {id_type, id_value}) and MERGE (item)-[:HAS_ID {is_default}]->(ext). No credit nodes.
Test skips unless MMM_NEO4J_URI, MMM_NEO4J_USER, MMM_NEO4J_PASSWORD are all set. pytest.skip otherwise. Never put a password in the repo. Regen still SQLite only.
from mmm... never from src.mmm...
```

---

## Queued after M1 movie + tvshow gates (not active)

- **`episodedetails` parse / render / roundtrip**
- **Milestone 2:** entity resolution into `mmm_core.db`
- **Milestone 3:** Go content scanner
- **Milestone 4:** Neo4j promotion on `CMP-03`
