# TESTING & DEPLOYMENT GUIDE
## Automated Verification & Cloud Deployment Strategy

---

### 1. Automated Test Execution & Results
The test suite in `backend/tests/test_rca_platform.py` executes 8 comprehensive integration and unit tests:

| Test Case | Description | Actual Result |
|---|---|---|
| `test_document_pdf_extraction` | Multi-page PDF extraction using PyMuPDF | **PASSED** (4/4 pages extracted) |
| `test_ocr_availability_probe` | Non-blocking Tesseract executable probe | **PASSED** |
| `test_hierarchical_chunking` | 1000-token chunk partitioning with page tracking | **PASSED** |
| `test_canonical_schema_validation` | Pydantic v2 strict contract serialization | **PASSED** |
| `test_llm_gateway_probe_and_execution` | Dynamic model probe & fallback execution | **PASSED** |
| `test_langgraph_pipeline_execution` | Full 10-node state machine execution | **PASSED** |
| `test_api_health_and_llm_status` | FastAPI health and model discovery endpoints | **PASSED** (HTTP 200) |
| `test_api_full_investigation_workflow` | End-to-end create ➡️ upload ➡️ edit ➡️ review | **PASSED** (HTTP 200) |

**Overall Result**: 8 passed in 62 seconds (100% pass rate).

---

### 2. Deployment Architecture (Target Strategy)

#### Frontend: Cloudflare Pages Direct Upload
- Static React production bundle is built using `npm run build` in `frontend/`.
- Output directory: `frontend/dist/`.
- Can be uploaded directly via Cloudflare Dashboard (Direct Upload) or Wrangler CLI.
- No public Git repository is created or exposed, respecting assignment terms.

#### Backend: Render Free Web Service
- Containerized or native Python FastAPI deployment.
- Environment variables configured on Render dashboard:
  - `DATABASE_URL`: Remote Neon PostgreSQL connection string.
  - `GROQ_API_KEY`: Server-side secret key.
  - `APP_MODE`: `normal`.
- Built-in `/health` and `/ready` endpoints support Render health probes and cold-start wake-up polling.

#### Database: Neon Serverless PostgreSQL
- Currently verified and reachable: project `calm-resonance-88794203`.
- SSL encrypted connection via `psycopg2`.
