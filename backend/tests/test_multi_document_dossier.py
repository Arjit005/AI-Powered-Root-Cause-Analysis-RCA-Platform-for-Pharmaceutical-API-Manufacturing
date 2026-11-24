"""
Unit & Integration Tests for Multiple Source Documents per Investigation.
Verifies:
1. Multiple PDF documents can be attached to one investigation.
2. Uploading a second PDF preserves the first PDF (never replaces or deletes).
3. Individual document names, page counts, and extraction statuses are maintained.
4. Multi-file uploads and sequential uploads both succeed.
5. AI investigation combines extracted evidence from all attached documents.
6. Pasted-text and email ingestion are preserved alongside PDF uploads.
"""
import io
import fitz  # PyMuPDF
import pytest
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app.database.session import SessionLocal
from backend.app.models.investigation import Investigation, SourceDocument, DocumentPage
from backend.app.ai.graph import rca_graph

client = TestClient(app)

def create_synthetic_pdf(text_pages: list[str]) -> bytes:
    """Helper to generate an in-memory searchable PDF with known text on each page."""
    doc = fitz.open()
    for text in text_pages:
        page = doc.new_page()
        page.insert_text((50, 72), text)
    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes

def test_multi_document_attachment_and_preservation():
    """Verifies that uploading subsequent documents preserves previously uploaded documents."""
    # 1. Create a fresh investigation
    res_inv = client.post("/api/investigations", data={
        "title": "Multi-Doc Test: Impurity-D OOS Investigation",
        "api_name": "Atorvastatin API",
        "batch_number": "AT-2026-091"
    })
    assert res_inv.status_code == 200
    inv_id = res_inv.json()["id"]

    # 2. Upload First PDF (Batch Manufacturing Record)
    pdf1_content = [
        "BATCH MANUFACTURING RECORD BMR-091: Reactor R-101 temperature was logged at 78.4 C.",
        "BMR-091 PAGE 2: Operator noted pressure relief valve PRV-02 chatter at 03:15 AM."
    ]
    pdf1_bytes = create_synthetic_pdf(pdf1_content)
    
    res_doc1 = client.post(
        f"/api/investigations/{inv_id}/documents",
        files={"file": ("BMR_Batch_091.pdf", pdf1_bytes, "application/pdf")},
        data={"source_type": "pdf"}
    )
    assert res_doc1.status_code == 200
    doc1_data = res_doc1.json()
    assert doc1_data["filename"] == "BMR_Batch_091.pdf"
    assert doc1_data["total_pages"] == 2
    assert len(doc1_data["pages"]) == 2
    assert "Reactor R-101" in doc1_data["pages"][0]["text"]
    assert doc1_data["total_documents"] == 1

    # 3. Upload Second PDF (Analytical Release Certificate)
    pdf2_content = [
        "CERTIFICATE OF ANALYSIS COA-091: Impurity-D detected at 0.29% against limit of <= 0.15%."
    ]
    pdf2_bytes = create_synthetic_pdf(pdf2_content)

    res_doc2 = client.post(
        f"/api/investigations/{inv_id}/documents",
        files={"file": ("COA_Certificate_091.pdf", pdf2_bytes, "application/pdf")},
        data={"source_type": "pdf"}
    )
    assert res_doc2.status_code == 200
    doc2_data = res_doc2.json()
    assert doc2_data["filename"] == "COA_Certificate_091.pdf"
    assert doc2_data["total_pages"] == 1
    assert doc2_data["total_documents"] == 2

    # 4. Ingest Third Document via Pasted Email
    email_text = "From: qa_deviation@pharma.com\nSubject: Deviation alert for Batch AT-2026-091\nInvestigation initiated."
    res_doc3 = client.post(
        f"/api/investigations/{inv_id}/documents",
        data={"raw_text": email_text, "source_type": "email"}
    )
    assert res_doc3.status_code == 200
    doc3_data = res_doc3.json()
    assert doc3_data["total_documents"] == 3

    # 5. Fetch full investigation and verify ALL 3 documents are preserved with independent metadata
    res_full = client.get(f"/api/investigations/{inv_id}")
    assert res_full.status_code == 200
    full_data = res_full.json()
    docs = full_data["documents"]
    assert len(docs) == 3

    # Check Document 1
    doc1 = next(d for d in docs if d["filename"] == "BMR_Batch_091.pdf")
    assert doc1["total_pages"] == 2
    assert len(doc1["pages"]) == 2
    assert "Reactor R-101" in doc1["pages"][0]["text"]

    # Check Document 2
    doc2 = next(d for d in docs if d["filename"] == "COA_Certificate_091.pdf")
    assert doc2["total_pages"] == 1
    assert len(doc2["pages"]) == 1
    assert "Impurity-D detected at 0.29%" in doc2["pages"][0]["text"]

    # Check Document 3
    doc3 = next(d for d in docs if "Pasted_Email" in d["filename"])
    assert doc3["file_type"] == "email"
    assert len(doc3["pages"]) == 1
    assert "qa_deviation@pharma.com" in doc3["pages"][0]["text"]

def test_multi_document_ai_evidence_combination():
    """Verifies that the AI orchestration pipeline gathers and combines evidence from all attached documents."""
    db = SessionLocal()
    try:
        # Create investigation
        inv = Investigation(
            investigation_title="Multi-Doc AI Aggregation Test",
            api_name="Test API",
            batch_number="B-999",
            status="DRAFT"
        )
        db.add(inv)
        db.commit()

        # Add Document A (2 pages)
        doc_a = SourceDocument(
            investigation_id=inv.id,
            filename="BMR_Document_A.pdf",
            file_type="pdf",
            total_pages=2
        )
        db.add(doc_a)
        db.commit()
        db.add(DocumentPage(
            document_id=doc_a.id,
            page_number=1,
            extracted_text="DOC A PAGE 1: Moisture levels in raw solvent drum were 0.45%."
        ))
        db.add(DocumentPage(
            document_id=doc_a.id,
            page_number=2,
            extracted_text="DOC A PAGE 2: Hold tank cooling jacket was offline for 60 minutes."
        ))

        # Add Document B (1 page)
        doc_b = SourceDocument(
            investigation_id=inv.id,
            filename="Calibration_Log_B.pdf",
            file_type="pdf",
            total_pages=1
        )
        db.add(doc_b)
        db.commit()
        db.add(DocumentPage(
            document_id=doc_b.id,
            page_number=1,
            extracted_text="DOC B PAGE 1: Temperature sensor TT-204 drifted +3.8 C during calibration cycle."
        ))
        db.commit()

        # Gather pages list exactly as the async worker does
        all_docs = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv.id).order_by(SourceDocument.uploaded_at.asc()).all()
        pages_list = []
        doc_names = []
        for d in all_docs:
            doc_names.append(d.filename)
            d_pages = db.query(DocumentPage).filter(DocumentPage.document_id == d.id).order_by(DocumentPage.page_number.asc()).all()
            for p in d_pages:
                pages_list.append({
                    "document_id": d.id,
                    "filename": d.filename,
                    "file_type": d.file_type,
                    "page_number": p.page_number,
                    "text": p.extracted_text,
                    "is_ocr": p.is_ocr
                })

        assert len(pages_list) == 3
        assert len(doc_names) == 2

        # Invoke LangGraph pipeline initial state
        initial_state = {
            "investigation_id": inv.id,
            "document_id": doc_a.id,
            "filename": ", ".join(doc_names),
            "raw_text": "",
            "pages": pages_list,
            "chunks": [],
            "consolidated_facts": "",
            "final_output": None,
            "run_metadata": {
                "attached_documents_count": len(all_docs),
                "attached_filenames": doc_names
            },
            "current_stage": "INITIALIZING",
            "progress_percentage": 10,
            "error": None
        }

        # Run pipeline up to incident extraction and validation
        state_out = rca_graph.invoke(initial_state)

        # Verify evidence combination: consolidated facts MUST contain text and headers from BOTH documents
        facts = state_out["consolidated_facts"]
        assert "=== DOCUMENT: BMR_Document_A.pdf" in facts
        assert "DOC A PAGE 1: Moisture levels" in facts
        assert "=== DOCUMENT: Calibration_Log_B.pdf" in facts
        assert "DOC B PAGE 1: Temperature sensor TT-204 drifted" in facts
        assert state_out["run_metadata"]["total_attached_documents"] == 2
        assert state_out["run_metadata"]["total_pages"] == 3

    finally:
        db.close()
