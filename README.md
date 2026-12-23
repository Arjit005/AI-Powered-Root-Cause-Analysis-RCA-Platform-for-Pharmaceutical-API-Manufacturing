# Enterprise AI-Powered Root Cause Analysis (RCA) Platform
### Pharmaceutical API Manufacturing - Quality Assurance Investigation Module

An evidence-grounded AI Root Cause Analysis (RCA) and CAPA recommendation platform tailored for Active Pharmaceutical Ingredient (API) manufacturers aligned with **ICH Q7**, **ICH Q9(R1)**, and **ICH Q10** guidelines.

---

## Key Highlights
- **8-Node LangGraph Orchestration:** Stateful pipeline with conditional error routing, deterministic evidence-density scoring, GMP gap detection, and structural output validation.
- **Multi-Document Dossier Ingestion:** Extracts and consolidates multi-page PDF evidence using PyMuPDF with two-tier hierarchical chunking and non-blocking OCR probing.
- **LLM Gateway with Fallback & Offline Mode:** Groq primary (`openai/gpt-oss-20b`) + fallback (`openai/gpt-oss-120b`), plus a zero-connectivity `offline_demo` mode for instant evaluation without API keys.
- **Human-in-the-Loop QA Safety:** AI-populated incident fields are locked for audit clarity, user edits are preserved across re-analysis runs, and CAPA items support explicit approve/reject/delete actions.
- **Dual-Engine Persistence:** Neon Serverless PostgreSQL for production and SQLite (`sqlite:///./demo.sqlite3`) for offline local demos.
- **Verified Quality:** 24/24 automated pytest checks passing across 5 test suites + GitHub Actions CI pipeline for backend tests and frontend production builds.

---

## LangGraph Workflow Architecture

```mermaid
flowchart LR
    A["1. Document Ingestion"] --> B["2. Incident Extraction"]
    B --> C["3. Schema Validation"]
    C -->|Valid| D["4. Evidence Assessment"]
    C -->|Error| X["END (FAILED)"]
    D --> E["5. Missing Info Detection"]
    E --> F["6. Method Selection"]
    F --> G["7. Root Cause Analysis (LLM)"]
    G -->|Valid| H["8. CAPA & Final Validation"]
    G -->|Error| X
    H --> Z["END (COMPLETED)"]
```

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Redux Toolkit, Tailwind CSS, Lucide Icons, Vite |
| **Backend API** | Python 3.13, FastAPI, Pydantic v2, Lifespan startup hooks |
| **AI Orchestration** | LangGraph (8-Node State Machine with strict failure routing) |
| **LLM Gateway** | Groq (`openai/gpt-oss-20b` Primary, `openai/gpt-oss-120b` Fallback) |
| **Document Engine** | PyMuPDF (`fitz`), Hierarchical Chunking, Tesseract OCR Probe |
| **Database** | SQLAlchemy + Alembic (Neon PostgreSQL / SQLite Demo Mode) |
| **Testing & CI** | Pytest (24 tests across 5 files), GitHub Actions CI |

---

## Quick Start

### 1. Environment Configuration
Copy `.env.example` to `.env` (or configure `backend/.env`):
```env
APP_MODE=offline_demo
DATABASE_URL=sqlite:///./demo.sqlite3
GROQ_PRIMARY_MODEL=openai/gpt-oss-20b
GROQ_FALLBACK_MODEL=openai/gpt-oss-120b
```
*(Set `APP_MODE=normal` and supply a PostgreSQL `DATABASE_URL` + Groq API key for live LLM execution.)*

### 2. Start Backend (FastAPI)
```bash
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
- Swagger UI: `http://localhost:8000/docs`
- Health Check: `http://localhost:8000/health`
- LLM Status: `http://localhost:8000/api/llm/status`

### 3. Start Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
- App URL: `http://localhost:5173`

---

## Automated Tests

```bash
python -m pytest backend/tests/ -v
```

| Test Suite | Coverage |
| :--- | :--- |
| `test_rca_platform.py` | PDF extraction, OCR probe, chunking, canonical schema, LLM gateway, LangGraph pipeline, full API workflow |
| `test_multi_document_dossier.py` | Multi-document attachment, preservation, and combined evidence extraction |
| `test_offline_demo_audit.py` | Complete isolation of `offline_demo` mode from live external services |
| `test_reanalysis_protection.py` | Preserves human QA edits across AI re-analysis runs |
| `test_api_client_normalization.py` | Frontend API URL normalization and canonical endpoint routing |

---

## Built-In Demo Scenario (`API-X-014`)
- **Scenario:** Out-of-Specification Impurity-D (`0.28%` vs limit `<= 0.15%`) during crystallization.
- **1-Click Run:** Click **"Load Scenario (API-X-014)"** in the navbar.
- **Sample Dossier:** `synthetic_data/API-X-014_OOS_Investigation_Dossier.pdf`.

---

## Documentation
- [Architecture Overview](docs/ARCHITECTURE.md)
- [Architecture Decisions](docs/ARCHITECTURE_DECISIONS.md)
- [AI & Evidence Grounding](docs/AI_AND_EVIDENCE.md)
- [Technical Walkthrough](docs/TECHNICAL_WALKTHROUGH.md)
- [Demo Script](docs/DEMO_SCRIPT.md)
- [Test & Deployment Guide](docs/TEST_AND_DEPLOYMENT.md)

---

## Repository Governance
In adherence to assignment terms, this repository remains local and is not published to public GitHub repositories.
