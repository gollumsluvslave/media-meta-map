# Project Specification: Media Meta Map (MMM)

- **Project Slug:** `media-meta-map`
- **Repo Path:** `C:\dev\media-meta-map`
- **Drive Docs Path:** `0925/03_software-engineering/02_projects/01_media-meta-map/`
- **External Data Root:** `MMM_DATA_DIR` (`C:\media-meta-map` on `0925-DEV`; strictly git-ignored and excluded from cloud sync)
- **Target Compute:** `CMP-02` (`0925-DEV`, `192.168.0.188`) for M1 `.nfo` roundtrip & bounded Cursor/Zed+Qwen builds; `CMP-03` (`RW-0925-Data`, `192.168.0.231`) for unified Plex/Jellyfin Docker stack and future Neo4j / DocumentDB
- **Status:** `Milestone 1 Complete — movie .nfo sidecar roundtrip (Python / pytest); optional Neo4j skipped until bolt env exists`

---

## 1. Mission Statement
> As an owner and consumer of various forms of media, I want a unified and consistent approach to managing metadata, content, and the relationships and insights between them, with full autonomy, offline replayability, and control over what I am interested in.

---

## 2. Strategic Approach & Language Boundaries

### Migration & Media Redundancy Context
Existing media and `.nfo` / artwork sidecars are being migrated across the `0925` storage layout onto `CMP-03` (`RW-0925-Data`) and `CMP-02` (`0925-DEV`) so `DAW2020` (`CMP-01`) stays lean for Cubase and `CMP-02` hosts the M1 `.nfo` roundtrip loop against isolated/sanitized data under `C:\media-meta-map` and `tests/`.

### Language Choice: Python for M1 `.nfo` Roundtrip; Go for M3 Content Scanner
- **Milestone 1 (Python + `pytest`):** Implement the `.nfo` ingest, persistence, and regeneration roundtrip in **Python** so everything stays under a single test runner (`pytest`), SQLite, and (optionally) local Neo4j (`bolt://localhost:7687`), while keeping single-operation tasks concise for Zed + local Qwen (`qwen2.5-coder` via Ollama).
- **Milestone 3+ (Go):** Defer **Go** to the M3 Content Scanner (and any shared `mmm_core.db` WAL/concurrency patterns once the `.nfo` metadata contract is proven) rather than splitting M1 across two languages.

### Privacy & Security Boundary
- Zero real personal media titles, adult entertainment metadata, local file paths, or live SQLite `.db` files may ever reside inside `C:\dev\media-meta-map` or `G:\My Drive\0925\`.
- All unit tests inside the repo must use synthetic or sanitized fixtures (`tests/`).
- Local AI assistance on `0925-DEV` uses Zed + local Ollama (`qwen2.5-coder` via Ollama).

---

## 3. Milestone 1 — `.nfo` Roundtrip Tracer Bullet (Python)
**Objective:** Prove a reliable `.nfo` roundtrip loop on `CMP-02` using Python: parse `.nfo` XML metadata into structured records, persist to SQLite (and optionally project to local Neo4j on `bolt://localhost:7687`), regenerate `.nfo` XML from stored state, and verify roundtrip fidelity with `pytest` before building out bulk scraping, entity resolution, or NAS Docker deployment.

### Scope (In)
1. **Config & External Data Bootstrap:** Resolve `MMM_DATA_DIR` (`C:\media-meta-map`) cleanly and keep runtime outputs/databases outside Git and cloud sync.
2. **`.nfo` Parse & Model Layer:** Parse movie `.nfo` XML (`<movie>` root, core fields, `<uniqueid>` entries, credits/genres as applicable) into typed Python models while preserving or explicitly handling optional/missing fields.
3. **SQLite & Optional Local Neo4j Persistence:** Persist parsed `.nfo` records/relationships into SQLite under `C:\media-meta-map`, with optional projection to a local Neo4j instance (`bolt://localhost:7687`) when enabled/available.
4. **`.nfo` Regeneration & Roundtrip Verification:** Regenerate `.nfo` XML from stored SQLite state and verify roundtrip fidelity against fixture `.nfo` inputs—explicitly distinguishing cosmetic XML differences (whitespace, indentation, element ordering) from semantic data or ID/relationship mismatches.
5. **Operation-Scoped `pytest` Suite:** Unit tests covering individual operations, edge cases ("warts" such as missing tags, multiple IDs/genres/credits, malformed XML), and roundtrip checks on sanitized fixtures.

### Scope (Out — Deferred / Parked for M1)
- `<tvshow>` / `episodedetails` `.nfo` parse, render, and roundtrip until the movie pipeline is proven.
- Bulk upstream scraping (Wikidata/Wikipedia/TMDb/TVDb/MusicBrainz) and full enrichment until `.nfo` roundtrip fidelity and schema contracts are proven.
- `03_mmm` Docker stack / Neo4j deployment on `CMP-03` until local `CMP-02` `.nfo` roundtrip and schema stabilise.
- Entity resolution / cross-source deduplication (`mmm_core.db`) and Go Content Scanner (M2/M3).
- UIs, dashboards, and multi-host job scheduling.

### Definition of Done (DoD)
- [x] `.nfo` ingest -> SQLite -> `.nfo` regeneration roundtrip proven in `pytest` on sanitized movie fixtures (`tmp_path`, not live `C:\media-meta-map`).
- [x] Optional local Neo4j projection exists; test **skips** until `MMM_NEO4J_*` env is set (skip is a pass for this spike). Regen still reads SQLite.
- [x] `pytest` unit tests pass on sanitized fixtures covering single operations, edge cases ("warts"), and roundtrip fidelity checks (`43 passed, 1 skipped`).
- [x] `spec.md`, `architecture.md`, and `tasks.md` reflect M1 completion and queue next steps (TV `.nfo`, domain `Movie`, M2 entity resolution).

> **Next Step:** Report M1 findings to Gemini / Drive docs. Next engineering work is parked until chosen: human smoke under `C:\media-meta-map`, bolt env for T22, TV `.nfo`, or M2 canonical `Movie`.

---

## 4. Roadmap (Post-M1 Roundtrip)
- **Milestone 2 (Entity Resolution & Core Schema):** Merge/resolve records and external IDs (`<uniqueid>`) into a clean canonical model/database (`mmm_core.db`).
- **Milestone 3 (Bulk Ingestion & Go Content Scanner):** Bulk `.nfo` / upstream ingestion and Go CLI Content Scanner indexing media holdings on `CMP-03`.
- **Milestone 4 (Neo4j Graph Promotion on `CMP-03`):** Promote resolved nodes and relationship edges into Neo4j on `CMP-03`.
- **Milestone 5 (DocumentDB Raw Store):** Archive raw documents/payloads in MongoDB/FerretDB on `CMP-03` as volume grows.

---

## Parking Lot
> Out-of-scope ideas and future expansions logged in 1–2 lines without expanding Milestone 1.
- [ ] **Canonical `Movie` / `Person` SQLite+Neo4j (replace sidecar `nfo_item`):** Park until movie `.nfo` roundtrip is proven; review when the domain is firm. M1 keeps `nfo_*` as the sidecar document.
- [ ] **TV / episode `.nfo` (`<tvshow>`, `episodedetails`):** Park until the movie roundtrip is solid; few TV holdings and lower Plex/Jellyfin priority.
- [ ] **Scrapy / `scrapy-poet` Upstream Spiders (Wikidata / Wikipedia / MusicBrainz):** Park clean upstream crawling and raw replay cache until M1 `.nfo` ingest/regen roundtrip is solid.
- [ ] **Go Content Scanner & Shared SQLite WAL:** Defer Go implementation and concurrent SQLite WAL/busy-timeout conventions to M3.
- [ ] **Local LLM Assisted Entity Matching:** Evaluate local Ollama models for ambiguous cross-source matching during M2.