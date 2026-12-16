# Rule: Privacy, Data Segregation & Environment Boundaries

1. **Zero Live Data in Repo:** Never create, commit, or reference real SQLite databases (`.db`, `.sqlite`), personal media lists, local library paths, or live `.nfo` files from a real collection inside `C:\dev\media-meta-map\`.
2. **Mandatory External Data Root:** All runtime outputs (working `.nfo` copies, regenerated `.nfo`, SQLite files) MUST resolve dynamically from the `MMM_DATA_DIR` environment variable. Fail fast with a clear error if `MMM_DATA_DIR` is unset.
3. **Synthetic Test Fixtures Only:** Unit and parser tests inside `tests/fixtures/` must use fictional, sanitized `.nfo` examples. Do not use real library titles, real people from a personal collection, or live paths. Real data stays under `C:\media-meta-map`.
4. **Zero Telemetry & Local-First:** Do not introduce SaaS analytics, cloud telemetry SDKs, or external hosted LLM calls in application code.
