"""
Comprehensive Automated Pytest Suite for Pharmaceutical AI-Powered RCA Platform.
Covers document ingestion, chunking, canonical schemas, LLM gateway, LangGraph, and FastAPI REST endpoints.
"""
import pytest
import os
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.schemas.canonical import (
    StructuredInvestigationOutput,
    ProductBatchInfo,
    IncidentDetails,
    EvidenceItem,
    EvidenceStatus,
    FiveWhysStep,
    VerificationStatus,
    FishboneAnalysis,
    RootCauseHypothesis,
    CAPAAction,
    CAPAType,
    HumanReviewStatus
)
from backend.app.services.document_service import DocumentProcessorService
from backend.app.ai.llm_gateway import LLMGatewayService
from backend.app.ai.graph import rca_graph

from backend.app.database.session import engine, Base
import backend.app.models.investigation  # noqa: F401
Base.metadata.create_all(bind=engine)

client = TestClient(app)

# --- 1. Document Extraction & OCR Tests ---

def test_document_pdf_extraction():
    pdf_path = os.path.join("synthetic_data", "API-X-014_OOS_Investigation_Dossier.pdf")
    assert os.path.exists(pdf_path), "Synthetic PDF dossier must exist"

    with open(pdf_path, "rb") as f:
        file_bytes = f.read()

    pages, doc_hash, is_scanned = DocumentProcessorService.extract_from_pdf(file_bytes, "API-X-014.pdf")
    assert len(pages) == 4, f"Expected 4 pages, extracted {len(pages)}"
    assert not is_scanned, "Searchable PDF should not be marked as scanned"
    assert len(doc_hash) == 64, "Checksum should be SHA-256 (64 hex characters)"
    assert "Impurity-D" in pages[0].text
    assert "RM-4091" in pages[1].text
    assert "CV-12" in pages[2].text

def test_ocr_availability_probe():
    ocr_res = DocumentProcessorService.check_ocr_availability()
    assert "available" in ocr_res
    assert "executable_path" in ocr_res
    assert isinstance(ocr_res["available"], bool)

def test_hierarchical_chunking():
    pdf_path = os.path.join("synthetic_data", "API-X-014_OOS_Investigation_Dossier.pdf")
    with open(pdf_path, "rb") as f:
        pages, _, _ = DocumentProcessorService.extract_from_pdf(f.read(), "API-X-014.pdf")

    chunks = DocumentProcessorService.create_hierarchical_chunks(pages, target_tokens=1000)
    assert len(chunks) >= 1
    for chunk in chunks:
        assert chunk.token_estimate > 0
        assert len(chunk.page_numbers) > 0

# --- 2. Canonical Schema Tests ---

def test_canonical_schema_validation():
    ev = EvidenceItem(
        evidence_id="ev-test-1",
        document_id="doc-1",
        filename="test.pdf",
        page_number=1,
        supporting_text="Test finding",
        evidence_type=EvidenceStatus.CONFIRMED_FACT
    )
    why = FiveWhysStep(
        step_id="why-1",
        sequence_number=1,
        question="Why did it happen?",
        proposed_answer="Because parameter shifted.",
        supporting_evidence_ids=["ev-test-1"],
        verification_status=VerificationStatus.EVIDENCE_SUPPORTED
    )
    capa = CAPAAction(
        capa_id="capa-1",
        action_type=CAPAType.CORRECTIVE,
        action_description="Replace seal",
        justification="Prevent leak",
        expected_outcome="Zero leak",
        suggested_effectiveness_check="Pressure test",
        review_status=HumanReviewStatus.PENDING_REVIEW
    )

    output = StructuredInvestigationOutput(
        investigation_title="Test OOS",
        product_batch=ProductBatchInfo(api_name="API-X", batch_number="B-100"),
        incident=IncidentDetails(incident_description="Test defect"),
        evidence=[ev],
        five_whys=[why],
        capa_recommendations=[capa]
    )

    dumped = output.model_dump()
    re_validated = StructuredInvestigationOutput.model_validate(dumped)
    assert re_validated.investigation_title == "Test OOS"
    assert re_validated.five_whys[0].sequence_number == 1

# --- 3. LLM Gateway & Dynamic Probe Tests ---

def test_llm_gateway_probe_and_execution():
    discovered = LLMGatewayService.probe_groq_models()
    assert isinstance(discovered, list)

    sample_dossier = """
    INVESTIGATION REPORT: Batch API-X-014
    Product: API-X (Active Pharmaceutical Ingredient)
    Incident: Out of Specification (OOS) - Impurity-D observed at 0.28% (Specification limit <= 0.15%).
    Manufacturing Stage: Stage-3 Crystallization.
    Findings: The secondary cooling loop sensor (TT-304) drifted +4.2 C above setpoint.
    Root Cause: Inadequate preventative maintenance and sensor calibration drift caused prolonged crystallization time and elevated impurity formation.
    CAPA: Recalibrate TT-304, replace RTD probe, update quarterly PM calibration schedule, revise SOP-API-304.
    """
    output, metadata = LLMGatewayService.execute_rca_pipeline(
        dossier_text=sample_dossier,
        document_id="doc-test",
        filename="Test_Report.pdf"
    )
    assert isinstance(output, StructuredInvestigationOutput)
    assert output.investigation_title != ""
    assert "provider" in metadata
    assert "model_id" in metadata

# --- 4. LangGraph Orchestration Test ---

def test_langgraph_pipeline_execution():
    initial_state = {
        "investigation_id": "inv-test-lg",
        "document_id": "doc-test-lg",
        "filename": "Investigation_Report.pdf",
        "raw_text": "",
        "pages": [{"page_number": 1, "text": "Batch API-X-014 Impurity-D exceeded specification."}],
        "chunks": [],
        "consolidated_facts": "",
        "final_output": None,
        "run_metadata": {},
        "current_stage": "INITIALIZING",
        "progress_percentage": 10,
        "error": None
    }
    final_state = rca_graph.invoke(initial_state)
    assert final_state.get("current_stage") == "COMPLETED"
    assert final_state.get("progress_percentage") == 100
    assert final_state.get("final_output") is not None
    assert "five_whys" in final_state["final_output"]

# --- 5. FastAPI REST API Integration Tests ---

def test_api_health_and_llm_status():
    r_health = client.get("/health")
    assert r_health.status_code == 200
    assert r_health.json()["status"] == "healthy"

    r_ready = client.get("/ready")
    assert r_ready.status_code == 200
    assert r_ready.json()["ready"] is True

    r_llm = client.get("/api/llm/status")
    assert r_llm.status_code == 200
    assert "primary_provider" in r_llm.json()

def test_api_full_investigation_workflow():
    # 1. Create Investigation
    r_create = client.post("/api/investigations", data={
        "title": "Automated Test RCA Investigation",
        "batch_number": "API-X-TEST",
        "api_name": "API-X"
    })
    assert r_create.status_code == 200
    inv = r_create.json()
    inv_id = inv["id"]

    # 2. Upload Document
    pdf_path = os.path.join("synthetic_data", "API-X-014_OOS_Investigation_Dossier.pdf")
    with open(pdf_path, "rb") as f:
        r_upload = client.post(
            f"/api/investigations/{inv_id}/documents",
            files={"file": ("API-X-014_OOS_Investigation_Dossier.pdf", f, "application/pdf")},
            data={"source_type": "pdf"}
        )
    assert r_upload.status_code == 200
    assert r_upload.json()["total_pages"] == 4

    # 3. Trigger Analysis Run
    r_run = client.post(f"/api/investigations/{inv_id}/analysis-runs")
    assert r_run.status_code == 200
    run_id = r_run.json()["run_id"]

    # 4. Check Run Status Endpoint
    r_status = client.get(f"/api/investigations/{inv_id}/analysis-runs/{run_id}")
    assert r_status.status_code == 200
    assert r_status.json()["status"] in ["QUEUED", "PROCESSING", "COMPLETED"]

    # 5. User Edit Field with Provenance Tracking
    r_edit = client.patch(f"/api/investigations/{inv_id}", json={
        "incident.incident_description": "User modified incident description for testing."
    })
    assert r_edit.status_code == 200
    prov = r_edit.json()["current_data"]["field_provenances"]["incident.incident_description"]
    assert prov["is_user_modified"] is True
    assert prov["provenance"] == "USER_EDITED"

    # 6. Formal QA Disposition Record
    r_review = client.post(f"/api/investigations/{inv_id}/review-decisions", json={
        "reviewer_name": "QA Lead Tester",
        "reviewer_role": "Senior Quality Assurance Auditor",
        "decision": "ACCEPTED_ALL",
        "comments": "Automated test validation complete."
    })
    assert r_review.status_code == 200
    assert r_review.json()["status"] == "decision_recorded"

    # 7. Check Audit Trail History
    r_history = client.get(f"/api/investigations/{inv_id}/history")
    assert r_history.status_code == 200
    assert len(r_history.json()) >= 1
    assert r_history.json()[0]["reviewer_name"] == "QA Lead Tester"
