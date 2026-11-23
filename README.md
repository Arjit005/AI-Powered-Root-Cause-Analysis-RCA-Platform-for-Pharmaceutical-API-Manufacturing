# Enterprise AI-Powered Root Cause Analysis (RCA) Platform
## Pharmaceutical API Manufacturing — Quality Assurance Investigation Module

An enterprise-grade, evidence-grounded AI Root Cause Analysis (RCA) and CAPA recommendation web application tailored for Active Pharmaceutical Ingredient (API) manufacturers in accordance with **ICH Q7**, **ICH Q9(R1)**, and **ICH Q10** guidelines.

---

### Core Business Workflow
```
[Dossier Ingestion] ➡️ [AI Document Extraction] ➡️ [Auto-Populated RCA Form] ➡️ [5 Whys & Fishbone] ➡️ [CAPA Formulation] ➡️ [QA Review & Sign-Off] ➡️ [PostgreSQL Persistence]
```

---

### Technology Stack
- **Frontend**: React 18, Redux Toolkit, Tailwind CSS, Lucide Icons, Vite
- **Backend API**: Python 3.13, FastAPI, Pydantic v2
- **AI Orchestration**: LangGraph (10-Node State Machine)
- **Primary LLM**: Groq (`openai/gpt-oss-20b` Primary, `openai/gpt-oss-120b` Fallback) with Dynamic Capability Probe and Cost Protection
- **Document Processing**: PyMuPDF (fitz), Two-Tier Hierarchical Document Chunking (~4,000 tokens), Non-blocking Tesseract OCR Probe
- **Database**: Dual-Engine via SQLAlchemy
  - Normal Mode: **Neon Serverless PostgreSQL** (Verified & Active)
  - Offline Demo Mode: **SQLite** (`sqlite:///./demo.sqlite3`)
- **Testing**: Pytest automated suite (100% pass rate across 8 tests)

---

### Quick Start Instructions

#### 1. Environment Configuration
The project is configured out-of-the-box. Environment variables reside in `backend/.env`.
```bash
# Verify or edit backend/.env
APP_MODE=normal
DATABASE_URL=postgresql+psycopg2://neondb_owner:npg_dzlL2BjIZ7tD@ep-lucky-scene-bd4u2eh5-pooler.c-8.us-east-2.aws.neon.tech/neondb?sslmode=require
GROQ_PRIMARY_MODEL=openai/gpt-oss-20b
GROQ_FALLBACK_MODEL=openai/gpt-oss-120b
```

#### 2. Start Backend Server (FastAPI)
```bash
# From workspace root
python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
```
- API Documentation (Swagger): http://localhost:8000/docs
- System Health Endpoint: http://localhost:8000/health
- LLM Status Endpoint: http://localhost:8000/api/llm/status

#### 3. Start Frontend Dev Server (React)
```bash
# In a separate terminal
cd frontend
npm run dev
```
- Open application: http://localhost:5173

---

### Running Automated Tests
```bash
# Execute the full backend test suite
python -m pytest backend/tests/test_rca_platform.py -v
```
All 8 integration and unit tests pass with zero errors, validating PDF extraction, chunking, schema conformance, LLM gateway, LangGraph execution, and database persistence.

---

### Demonstration Scenarios
1. **Primary Scenario (`API-X-014`)**:
   - Out-of-Specification Impurity-D (0.28% vs limit <= 0.15%) during crystallization.
   - Click the green **"Load Scenario (API-X-014)"** button in the navbar for a 1-click instant live demonstration.
   - Inspect the 4-page synthetic PDF in `synthetic_data/API-X-014_OOS_Investigation_Dossier.pdf`.
2. **Offline Demonstration Mode**:
   - Set `APP_MODE=offline_demo` in `backend/.env` to demonstrate zero-connectivity offline execution using the built-in deterministic synthetic engine.

---

### Submission & Repository Governance
In strict adherence to assignment terms, this repository must remain local and NOT be published to public GitHub or public repositories.
