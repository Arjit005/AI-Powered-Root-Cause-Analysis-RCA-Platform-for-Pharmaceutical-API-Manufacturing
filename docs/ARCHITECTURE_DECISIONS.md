# ARCHITECTURE DECISION RECORDS (ADR)
## Enterprise AI-Powered Root Cause Analysis (RCA) Platform — Pharmaceutical API Manufacturing

### ADR-001: Canonical Data Contracts as Single Source of Truth
- **Status**: Accepted
- **Context**: Disparate JSON structures across AI outputs, backend services, database rows, and React components lead to brittle parsing errors and desynchronization.
- **Decision**: Define canonical Pydantic v2 models in `backend/app/schemas/canonical.py`. All LangGraph nodes, database serialization, and FastAPI responses must strictly conform to these models. TypeScript types for the frontend will directly mirror this schema.
- **Consequences**: Strict type safety, deterministic validations, schema versioning support (`schema_version: "1.0.0"`).

---

### ADR-002: Dual-Engine Database Architecture (Neon PostgreSQL + Local SQLite Demo Mode)
- **Status**: Accepted
- **Context**: Normal production runs require PostgreSQL (specifically Neon Serverless PostgreSQL), but strict assignment evaluation rules demand a 100% fail-safe offline demonstration mode without internet or cloud dependencies. Local Windows machine lacks `psql`.
- **Decision**: Use SQLAlchemy ORM with dialect-neutral column types (generic `sqlalchemy.types.JSON`, `String(36)` UUIDs). In `APP_MODE=normal`, connect to remote Neon PostgreSQL via SQLAlchemy with SSL. In `APP_MODE=offline_demo`, point to local `sqlite:///./demo.sqlite3`. Never silently downgrade in normal mode; report connection issues cleanly. Alembic will use `render_as_batch=True` to support SQLite table operations.
- **Consequences**: Zero local `psql` requirement, seamless execution in both cloud and offline environments.

---

### ADR-003: LLM Gateway with Dynamic Capability Probe and Cost Protection
- **Status**: Accepted
- **Context**: Groq is primary (`openai/gpt-oss-20b` primary, `openai/gpt-oss-120b` opt-in fallback). OpenRouter is optional backup. Rate limits (TPM) and model availability risks require defensive gateway architecture.
- **Decision**: Centralize all LLM calls in `backend/app/ai/llm_gateway.py`.
  1. On startup or first call, probe `/openai/v1/models` to discover account-permitted models.
  2. If the configured primary model is not provisioned or returns 404, smoothly route to the active high-capability model (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant`) and record exact fallback provenance.
  3. Strictly enforce `OPENROUTER_ALLOW_PAID_FALLBACK=false` to prevent surprise bills.
  4. In `APP_MODE=offline_demo`, bypass external network calls entirely and serve deterministic precomputed synthetic results.
- **Consequences**: Zero 404/runtime crash risk, strict budget control, audit trail of model used for every investigation run.

---

### ADR-004: Two-Tier Hierarchical Document Chunking with Global Entity Reconciliation
- **Status**: Accepted
- **Context**: Pharmaceutical dossiers (Batch records, OOS reports) range from 10 to 40 pages. Directly sending all text triggers Groq TPM limits (6,000 TPM limit). Chunk-isolated extraction loses cross-page causal links (e.g. raw material lot on Page 2 and OOS moisture assay on Page 11).
- **Decision**:
  - **Tier 1 (Chunk-Level Ingestion)**: Extract page-by-page text via PyMuPDF. Chunk into ~4,000 token segments with 150 token overlap. Extract structured facts (lots, equipment, readings, dates) with precise page numbers.
  - **Tier 2 (Global Entity Reconciliation & Synthesis)**: Consolidate facts in application code. Correlate materials, equipment, and observations across pages. Send only condensed verified facts to LangGraph for 5 Whys, Fishbone, and CAPA.
- **Consequences**: Completely avoids TPM rate limits while preserving cross-page causal relationships and exact source provenance.

---

### ADR-005: Database-Backed Asynchronous Analysis Runs with Polling
- **Status**: Accepted
- **Context**: End-to-end multi-chunk extraction and LangGraph synthesis can take 15-35 seconds. Cloudflare Pages and Render Free proxies drop connections after 30-60 seconds (HTTP 504 / 524 timeouts). In-memory background tasks lose state if Render restarts.
- **Decision**: Store analysis runs in database table `analysis_runs` with discrete stages (`QUEUED`, `INGESTING`, `CHUNKING`, `EXTRACTING`, `SYNTHESIZING`, `COMPLETED`, `FAILED`). FastAPI launches background execution updating the DB run record. React frontend polls `GET /api/investigations/{id}/analysis-runs/{run_id}` with live visual progress feedback.
- **Consequences**: Immune to gateway timeouts; durable stage tracking; safe restart and retry.

---

### ADR-006: Immutable Analysis Versions and Field-Level Provenance Protection
- **Status**: Accepted
- **Context**: When quality analysts edit extracted fields or when re-analysis is executed, naive overwrites erase human work. Generic 3-way JSON merges cause data corruption in nested trees.
- **Decision**:
  - Each analysis run generates an immutable record (`run_id`).
  - Form fields maintain provenance: `AI_EXTRACTED`, `USER_EDITED`, `MANUALLY_SUPPLIED`, `NOT_FOUND`.
  - Re-analysis yields a proposed version without modifying existing user fields.
  - Front-end displays a side-by-side diff allowing selective acceptance of proposed updates.
  - 5 Whys and Fishbone entities use server-generated stable UUIDs.
- **Consequences**: Preserves analyst edits; provides full GMP-style audit trail.

---

### ADR-007: Non-Blocking Tesseract OCR Verification
- **Status**: Accepted
- **Context**: Scanned PDFs with image-only pages occur in pharmaceutical manufacturing. However, Tesseract binary may not be installed on local Windows or standard Python containers.
- **Decision**: Check `shutil.which('tesseract')` before invoking OCR. If present, run OCR on blank/scanned pages. If absent, flag page as `SCANNED_NEEDS_OCR` and present a clear prompt asking user to provide electronic text in the text/email tab without crashing.
- **Consequences**: Robust handling of scanned documents with zero runtime exception crashes.
