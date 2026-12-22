# Rule: Media Meta Map Architecture & Milestone 1 Scope

1. **Five-Stage `.nfo` Loop (Python):** Keep stages strictly decoupled:
   - `Parse`: `.nfo` XML bytes -> typed `NfoRecord`.
   - `Store`: idempotent SQLite upsert under `tmp_path` in tests, or `MMM_DATA_DIR` at runtime.
   - `Load`: rebuild `NfoRecord` from SQLite.
   - `Render`: deterministic `.nfo` XML from `NfoRecord`.
   - `Compare`: semantic / canonical field comparison (not raw XML string equality).
2. **Optional Local Neo4j:** Project from `NfoRecord` to local Neo4j (`bolt://localhost:7687`) only after movie SQLite roundtrip tests pass. Regen always reads SQLite, never Neo4j. Do not implement `<tvshow>` parse/render while Milestone 1 is active.
3. **SQLite Hygiene:** Always enable `PRAGMA foreign_keys = ON;`, `PRAGMA journal_mode = WAL;`, and `PRAGMA busy_timeout = 5000;` on connection initialization.
4. **Anti-Tangent Guardrail:** Do not implement Scrapy / `scrapy-poet` crawlers, CMP-03 Docker, entity resolution (`mmm_core.db`), Go content scanners, or UIs while Milestone 1 is active. Do not rename `nfo_item` to `movie`; SQLite is the `.nfo` sidecar document for this spike. Log ideas to `spec.md` -> `## Parking Lot`.
5. **Language Boundary:** Milestone 1 is Python + `pytest`. Go is reserved for the M3 content scanner.
