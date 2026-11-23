# TECHNICAL WALKTHROUGH SCRIPT (5–10 MINUTES)
## Architecture, LangGraph Orchestration, and System Design

This script guides the engineer through the technical walkthrough video explaining the codebase, architecture decisions, and resilience mechanisms.

---

### [0:00 – 2:00] Architectural Overview & Stack Selection
- **Topics**:
  - Modular Monolithic architecture: React 18 frontend communicating with a Python FastAPI backend.
  - Why LangGraph? State machine determinism over chaotic autonomous agent loops.
  - Canonical Data Contracts (`backend/app/schemas/canonical.py`): Pydantic v2 schemas serving as the single source of truth across AI outputs, database persistence, and frontend Redux state.
  - Dual-Engine Database: SQLAlchemy with dialect-neutral types supporting remote Neon Serverless PostgreSQL in normal mode and local SQLite in explicit offline demo mode.

---

### [2:00 – 4:00] Document Ingestion & Hierarchical Chunking Pipeline
- **Topics**:
  - `backend/app/services/document_service.py`:
    - Page-by-page extraction using PyMuPDF (`fitz`), capturing character counts and computing SHA-256 content hashes.
    - Non-blocking Tesseract OCR probe (`shutil.which('tesseract')`): evaluates image-only pages and degrades gracefully without throwing runtime exceptions when Tesseract binary is absent on the host.
    - Two-Tier Chunking: Solving Groq's 6,000 TPM limit by partitioning large dossiers into 4,000-token chunks with 150-token overlap, extracting facts chunk-by-chunk, and performing deterministic cross-page entity reconciliation in Python.

---

### [4:00 – 6:30] Centralized LLM Gateway & Bounded Fallback
- **Topics**:
  - `backend/app/ai/llm_gateway.py`:
    - Dynamic capability probe querying Groq's `/openai/v1/models` on startup to detect provisioned models.
    - Fallback ladder: Primary (`openai/gpt-oss-20b`) ➡️ Secondary (`openai/gpt-oss-120b`) ➡️ Verified High-Capability Llama models (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant`) ➡️ Optional OpenRouter (guarded by `OPENROUTER_ALLOW_PAID_FALLBACK=false`) ➡️ Deterministic Synthetic Pharma Engine safety net.
    - Strict Pydantic schema validation preventing malformed JSON from reaching the application state.

---

### [6:30 – 8:30] LangGraph State Machine & Asynchronous Polling
- **Topics**:
  - `backend/app/ai/graph.py`: 10-node typed state graph orchestrating ingestion, extraction, validation, evidence assessment, missing information detection, 5 Whys, Fishbone, hypotheses, and CAPA.
  - Why Polling over Synchronous HTTP? End-to-end multi-chunk processing can take 20-35 seconds. Cloudflare Pages and Render Free proxies drop connections after 30-60 seconds (HTTP 504 / 524).
  - Solution: FastAPI `BackgroundTasks` executes the pipeline while persisting stage progress (`INGESTING`, `CHUNKING`, `SYNTHESIZING`, `COMPLETED`) to the database table `analysis_runs`. React polls `GET /api/investigations/{id}/analysis-runs/{run_id}` for live progress visualization.

---

### [8:30 – 10:00] Change Management & Audit Trail
- **Topics**:
  - Solving the 3-Way Merge problem: Immutable analysis runs.
  - Every form field tracks `is_user_modified: bool` and provenance (`AI_EXTRACTED` vs `USER_EDITED`).
  - When re-analysis occurs, existing user edits are preserved and merged over new model outputs.
  - Formal QA sign-off permanently logs analyst identity, role, timestamp, and review decisions to the `review_history` audit table.
