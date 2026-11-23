# SYSTEM ARCHITECTURE SPECIFICATION
## Enterprise AI-Powered Root Cause Analysis (RCA) Platform

---

### 1. High-Level System Architecture
```
┌────────────────────────────────────────────────────────────────────────┐
│                          REACT 18 FRONTEND                             │
│  Three-Panel Workspace: Left (Dossier) | Center (RCA) | Right (AI)     │
│  State Management: Redux Toolkit (Field-Level Provenance & Tracking)   │
└───────────────────────────────────┬────────────────────────────────────┘
                                    │ HTTP REST (JSON / Multipart)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        FASTAPI REST BACKEND                            │
│  - Routes: /api/investigations, /documents, /analysis-runs, /save      │
│  - Async Polling Engine: BackgroundTasks + DB Stage Tracking           │
└───────────────────┬───────────────────────────────┬────────────────────┘
                    │                               │
                    ▼                               ▼
┌─────────────────────────────────────┐  ┌───────────────────────────────┐
│       LANGGRAPH RCA ORCHESTRATOR    │  │       DUAL-ENGINE DATABASE    │
│  10-Node State Machine:             │  │  SQLAlchemy ORM               │
│  - Document Ingestion               │  │  Normal Mode: Neon Postgres   │
│  - Incident Extraction              │  │  Demo Mode: SQLite            │
│  - Schema Validation                │  │  Tables:                      │
│  - Evidence Assessment              │  │  - investigations             │
│  - Missing Information Detection    │  │  - source_documents           │
│  - Method Selection                 │  │  - document_pages             │
│  - 5 Whys & Fishbone (6Ms)          │  │  - analysis_runs              │
│  - Root Cause Hypotheses            │  │  - review_history (Audit)     │
│  - CAPA Generation                  │  └───────────────────────────────┘
│  - Final Output Validation          │
└───────────────────┬─────────────────┘
                    │
                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                     CENTRALIZED LLM GATEWAY                            │
│  - Groq Primary: openai/gpt-oss-20b                                    │
│  - Groq Fallback: openai/gpt-oss-120b                                  │
│  - Dynamic Capability Probe (/openai/v1/models)                        │
│  - Optional OpenRouter Backup (Cost Protected: Free Only)              │
│  - Deterministic Synthetic Pharma Engine (Offline Demo Safety Net)     │
└────────────────────────────────────────────────────────────────────────┘
```

---

### 2. Key Architectural Decisions (ADR Summary)
1. **Canonical Schema Contract**: Backend `canonical.py` is the single source of truth for all JSON representations across AI, database, and React components.
2. **Two-Tier Chunking & Entity Reconciliation**: Multi-page documents (~4,000 token chunks) are parsed chunk-by-chunk with page references, then reconciled in Python to bridge cross-page evidence without blowing token rate limits.
3. **Immutable Analysis Runs**: Re-analysis creates a new run ID without destroying existing user edits. Field provenance (`AI_EXTRACTED` vs `USER_EDITED`) is preserved.
4. **Resilient Gateway**: Checks active Groq account models on the fly; falls back cleanly to verified models (`llama-3.3-70b-versatile` / `llama-3.1-8b-instant`) or synthetic precomputed fixtures without 404 crashes.
