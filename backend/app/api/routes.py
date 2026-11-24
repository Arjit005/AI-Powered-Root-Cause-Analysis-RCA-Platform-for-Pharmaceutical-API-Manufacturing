"""
FastAPI REST Routes for Pharmaceutical Root Cause Analysis (RCA).
Provides document upload, async analysis execution with polling, user editing, and persistence.
"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import uuid
import logging

from backend.app.database.session import get_db, check_db_connection
from backend.app.models.investigation import Investigation, SourceDocument, DocumentPage, AnalysisRun, ReviewHistory
from backend.app.services.document_service import DocumentProcessorService
from backend.app.schemas.canonical import StructuredInvestigationOutput, HumanReviewStatus
from backend.app.core.config import settings
from backend.app.ai.llm_gateway import LLMGatewayService
from backend.app.ai.graph import rca_graph

from sqlalchemy.orm.attributes import flag_modified

logger = logging.getLogger(__name__)
router = APIRouter()

# --- Health & Readiness ---

@router.get("/health")
def health_check():
    db_status = check_db_connection()
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "database": db_status,
        "app_mode": settings.APP_MODE
    }

@router.get("/ready")
def readiness_check():
    db_status = check_db_connection()
    is_ready = db_status.get("status") == "connected"
    return {
        "ready": is_ready,
        "mode": settings.APP_MODE,
        "details": db_status
    }

@router.get("/api/llm/status")
def get_llm_status():
    discovered_models = LLMGatewayService.probe_groq_models()
    return {
        "app_mode": settings.APP_MODE,
        "primary_provider": "Groq" if settings.APP_MODE == "normal" else "Simulated Pharma Engine",
        "configured_primary_model": settings.GROQ_PRIMARY_MODEL,
        "configured_fallback_model": settings.GROQ_FALLBACK_MODEL,
        "active_models_available": discovered_models,
        "has_groq_key": bool(settings.GROQ_API_KEY),
        "has_openrouter_key": bool(settings.OPENROUTER_API_KEY),
        "ocr_available": DocumentProcessorService.check_ocr_availability()["available"]
    }

# --- Investigations CRUD ---

@router.post("/api/investigations")
def create_investigation(
    title: str = Form("New RCA Investigation"),
    batch_number: Optional[str] = Form(None),
    api_name: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    inv_id = str(uuid.uuid4())
    display_id = f"INV-{datetime.utcnow().year}-{str(uuid.uuid4())[:6].upper()}"
    initial_structure = {
        "schema_version": "1.0.0",
        "investigation_title": title,
        "product_batch": {
            "api_name": api_name or "",
            "batch_number": batch_number or ""
        },
        "incident": {
            "incident_date": datetime.utcnow().strftime("%Y-%m-%d"),
            "manufacturing_stage": "",
            "incident_description": "",
            "expected_result": "",
            "observed_result": "",
            "incident_category": "OOS"
        },
        "process": {
            "equipment_ids": [],
            "raw_materials": [],
            "process_parameters": {},
            "manufacturing_observations": ""
        },
        "containment": {
            "immediate_actions": []
        },
        "evidence": [],
        "missing_information": [],
        "five_whys": [],
        "fishbone": {
            "factors": []
        },
        "root_cause_hypotheses": [],
        "capa_recommendations": [],
        "field_provenances": {}
    }

    investigation = Investigation(
        id=inv_id,
        investigation_title=title,
        investigation_id_display=display_id,
        api_name=api_name,
        batch_number=batch_number,
        status="DRAFT",
        current_data=initial_structure
    )
    db.add(investigation)
    db.commit()
    db.refresh(investigation)
    return investigation

@router.get("/api/investigations")
def list_investigations(db: Session = Depends(get_db)):
    investigations = db.query(Investigation).order_by(Investigation.updated_at.desc()).all()
    results = []
    for inv in investigations:
        results.append({
            "id": inv.id,
            "investigation_id_display": inv.investigation_id_display,
            "investigation_title": inv.investigation_title,
            "api_name": inv.api_name,
            "batch_number": inv.batch_number,
            "status": inv.status,
            "created_at": inv.created_at.isoformat() if inv.created_at else None,
            "updated_at": inv.updated_at.isoformat() if inv.updated_at else None,
            "has_data": bool(inv.current_data)
        })
    return results

@router.get("/api/investigations/{inv_id}")
def get_investigation(inv_id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    docs = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv_id).all()
    runs = db.query(AnalysisRun).filter(AnalysisRun.investigation_id == inv_id).order_by(AnalysisRun.start_time.desc()).all()
    history = db.query(ReviewHistory).filter(ReviewHistory.investigation_id == inv_id).order_by(ReviewHistory.review_timestamp.desc()).all()

    documents_payload = []
    latest_doc_pages = []
    for d in docs:
        doc_pages = db.query(DocumentPage).filter(DocumentPage.document_id == d.id).order_by(DocumentPage.page_number.asc()).all()
        pages_list = [
            {
                "page_number": p.page_number,
                "text": p.extracted_text,
                "char_count": p.char_count,
                "is_ocr": p.is_ocr
            } for p in doc_pages
        ]
        if not latest_doc_pages and pages_list:
            latest_doc_pages = pages_list
        documents_payload.append({
            "id": d.id,
            "filename": d.filename,
            "file_type": d.file_type,
            "total_pages": d.total_pages,
            "is_scanned_ocr": d.is_scanned_ocr,
            "uploaded_at": d.uploaded_at.isoformat() if d.uploaded_at else None,
            "pages": pages_list
        })

    return {
        "investigation": {
            "id": inv.id,
            "investigation_id_display": inv.investigation_id_display,
            "investigation_title": inv.investigation_title,
            "api_name": inv.api_name,
            "batch_number": inv.batch_number,
            "status": inv.status,
            "created_at": inv.created_at.isoformat() if inv.created_at else None,
            "updated_at": inv.updated_at.isoformat() if inv.updated_at else None,
            "current_data": inv.current_data
        },
        "documents": documents_payload,
        "latest_document_pages": latest_doc_pages,
        "latest_run": {
            "run_id": runs[0].id,
            "status": runs[0].status,
            "current_stage": runs[0].current_stage,
            "progress_percentage": runs[0].progress_percentage,
            "provider": runs[0].provider,
            "model_id": runs[0].model_id,
            "fallback_used": runs[0].fallback_used
        } if runs else None,
        "review_history_count": len(history)
    }

# --- Document Ingestion ---

@router.get("/api/investigations/{inv_id}/documents/{doc_id}/pages")
def get_document_pages(inv_id: str, doc_id: str, db: Session = Depends(get_db)):
    pages = db.query(DocumentPage).filter(DocumentPage.document_id == doc_id).order_by(DocumentPage.page_number.asc()).all()
    return [
        {
            "page_number": p.page_number,
            "text": p.extracted_text,
            "char_count": p.char_count,
            "is_ocr": p.is_ocr
        } for p in pages
    ]

@router.post("/api/investigations/{inv_id}/documents")
async def upload_document(
    inv_id: str,
    file: Optional[UploadFile] = File(None),
    files: Optional[List[UploadFile]] = File(None),
    raw_text: Optional[str] = Form(None),
    source_type: str = Form("pdf"),  # pdf, text, email
    db: Session = Depends(get_db)
):
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    incoming_files: List[UploadFile] = []
    if files:
        incoming_files.extend(files)
    if file and file not in incoming_files:
        incoming_files.append(file)

    created_docs = []

    if incoming_files:
        for f in incoming_files:
            content_bytes = await f.read()
            if len(content_bytes) > 25 * 1024 * 1024:
                raise HTTPException(status_code=400, detail=f"File '{f.filename}' exceeds maximum 25MB limit")
            
            f_source_type = "pdf" if f.filename.lower().endswith(".pdf") else "text"
            if f.filename.lower().endswith(".pdf"):
                f_pages, f_hash, f_scanned = DocumentProcessorService.extract_from_pdf(content_bytes, f.filename)
            else:
                text_str = content_bytes.decode("utf-8", errors="replace")
                f_pages, f_hash = DocumentProcessorService.extract_from_raw_text(text_str, f_source_type)
                f_scanned = False

            f_doc_id = str(uuid.uuid4())
            source_doc = SourceDocument(
                id=f_doc_id,
                investigation_id=inv_id,
                filename=f.filename,
                file_type=f_source_type,
                file_size_bytes=sum(p.char_count for p in f_pages),
                content_hash=f_hash,
                total_pages=len(f_pages),
                is_scanned_ocr=f_scanned,
                raw_content=None
            )
            db.add(source_doc)

            for p in f_pages:
                page_record = DocumentPage(
                    id=str(uuid.uuid4()),
                    document_id=f_doc_id,
                    page_number=p.page_number,
                    extracted_text=p.text,
                    is_ocr=p.is_ocr,
                    char_count=p.char_count
                )
                db.add(page_record)

            created_docs.append({
                "doc_id": f_doc_id,
                "filename": f.filename,
                "pages": f_pages,
                "is_scanned": f_scanned
            })
    elif raw_text:
        pages_data, doc_hash = DocumentProcessorService.extract_from_raw_text(raw_text, source_type)
        filename = f"Pasted_{source_type.capitalize()}_Content.txt"
        doc_id = str(uuid.uuid4())
        source_doc = SourceDocument(
            id=doc_id,
            investigation_id=inv_id,
            filename=filename,
            file_type=source_type,
            file_size_bytes=sum(p.char_count for p in pages_data),
            content_hash=doc_hash,
            total_pages=len(pages_data),
            is_scanned_ocr=False,
            raw_content=raw_text
        )
        db.add(source_doc)

        for p in pages_data:
            page_record = DocumentPage(
                id=str(uuid.uuid4()),
                document_id=doc_id,
                page_number=p.page_number,
                extracted_text=p.text,
                is_ocr=p.is_ocr,
                char_count=p.char_count
            )
            db.add(page_record)

        created_docs.append({
            "doc_id": doc_id,
            "filename": filename,
            "pages": pages_data,
            "is_scanned": False
        })
    else:
        raise HTTPException(status_code=400, detail="Either a file upload or raw text must be provided")

    db.commit()

    # Query all attached documents for this investigation
    all_docs = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv_id).order_by(SourceDocument.uploaded_at.asc()).all()
    all_docs_payload = []
    for d in all_docs:
        d_pages = db.query(DocumentPage).filter(DocumentPage.document_id == d.id).order_by(DocumentPage.page_number.asc()).all()
        all_docs_payload.append({
            "id": d.id,
            "filename": d.filename,
            "file_type": d.file_type,
            "total_pages": d.total_pages,
            "is_scanned_ocr": d.is_scanned_ocr,
            "uploaded_at": d.uploaded_at.isoformat() if d.uploaded_at else None,
            "pages": [
                {
                    "page_number": p.page_number,
                    "text": p.extracted_text,
                    "char_count": p.char_count,
                    "is_ocr": p.is_ocr
                } for p in d_pages
            ]
        })

    latest = created_docs[-1]
    return {
        "document_id": latest["doc_id"],
        "filename": latest["filename"],
        "total_pages": len(latest["pages"]),
        "is_scanned": latest["is_scanned"],
        "pages": [
            {
                "page_number": p.page_number,
                "text": p.text,
                "char_count": p.char_count,
                "is_ocr": p.is_ocr
            } for p in latest["pages"]
        ],
        "documents": all_docs_payload,
        "total_documents": len(all_docs)
    }

@router.delete("/api/investigations/{inv_id}/documents/{doc_id}")
def delete_document(inv_id: str, doc_id: str, db: Session = Depends(get_db)):
    """Deletes an attached document and its associated extracted pages."""
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    doc = db.query(SourceDocument).filter(
        SourceDocument.id == doc_id,
        SourceDocument.investigation_id == inv_id
    ).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete all extracted pages for this document
    db.query(DocumentPage).filter(DocumentPage.document_id == doc_id).delete()
    # Delete source document record
    db.delete(doc)
    db.commit()

    # Fetch remaining attached documents
    remaining = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv_id).order_by(SourceDocument.uploaded_at.asc()).all()
    all_docs_payload = [
        {
            "id": d.id,
            "filename": d.filename,
            "file_type": d.file_type,
            "total_pages": d.total_pages,
            "is_scanned_ocr": d.is_scanned_ocr,
            "uploaded_at": d.uploaded_at.isoformat() if d.uploaded_at else None
        } for d in remaining
    ]

    return {
        "status": "deleted",
        "deleted_document_id": doc_id,
        "documents": all_docs_payload,
        "total_documents": len(remaining)
    }

# --- Asynchronous Analysis Execution with BackgroundTasks & DB Persistence ---

def run_rca_workflow_async(run_id: str, inv_id: str, doc_id: Optional[str] = None):
    """Executes the LangGraph pipeline in the background and updates DB stage/status."""
    from backend.app.database.session import SessionLocal
    db = SessionLocal()
    try:
        run_record = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
        if not run_record:
            return

        run_record.status = "PROCESSING"
        run_record.current_stage = "GATHERING_DOCUMENT_PAGES"
        run_record.progress_percentage = 10
        db.commit()

        # Fetch ALL source documents for this investigation
        all_docs = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv_id).order_by(SourceDocument.uploaded_at.asc()).all()
        
        pages_list = []
        doc_names = []
        primary_doc_id = doc_id or (all_docs[0].id if all_docs else "doc-001")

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

        # Fallback if no docs query returned but doc_id was passed
        if not pages_list and doc_id:
            pages = db.query(DocumentPage).filter(DocumentPage.document_id == doc_id).order_by(DocumentPage.page_number.asc()).all()
            doc = db.query(SourceDocument).filter(SourceDocument.id == doc_id).first()
            if doc:
                doc_names.append(doc.filename)
            for p in pages:
                pages_list.append({
                    "document_id": doc_id,
                    "filename": doc.filename if doc else "Investigation_Document.pdf",
                    "file_type": doc.file_type if doc else "pdf",
                    "page_number": p.page_number,
                    "text": p.extracted_text,
                    "is_ocr": p.is_ocr
                })

        filename = ", ".join(doc_names) if doc_names else "Investigation_Document.pdf"

        # Update stage
        run_record.current_stage = "LANGGRAPH_ORCHESTRATION"
        run_record.progress_percentage = 35
        db.commit()

        # Execute LangGraph
        initial_state = {
            "investigation_id": inv_id,
            "document_id": primary_doc_id,
            "filename": filename,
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
            "progress_percentage": 35,
            "error": None
        }

        final_state = rca_graph.invoke(initial_state)

        if final_state.get("error"):
            run_record.status = "FAILED"
            run_record.error_message = final_state.get("error")
            run_record.completion_time = datetime.utcnow()
            db.commit()
            return

        final_output = final_state.get("final_output")
        meta = final_state.get("run_metadata", {})

        # Update run record
        run_record.status = "COMPLETED"
        run_record.current_stage = "COMPLETED"
        run_record.progress_percentage = 100
        run_record.structured_output = final_output
        run_record.provider = meta.get("provider", "Groq")
        run_record.model_id = meta.get("model_id", settings.GROQ_PRIMARY_MODEL)
        run_record.fallback_used = meta.get("fallback_used", False)
        run_record.fallback_reason = meta.get("fallback_reason")
        run_record.completion_time = datetime.utcnow()

        # Update investigation active state and top-level fields
        inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
        if inv and final_output:
            # Preserve existing user-edited fields if this is a re-analysis
            existing_data = inv.current_data
            if existing_data and "field_provenances" in existing_data:
                # Merge existing user-modified values over new AI output
                if "field_provenances" not in final_output:
                    final_output["field_provenances"] = {}
                for field_path, prov in existing_data["field_provenances"].items():
                    if prov.get("is_user_modified"):
                        final_output["field_provenances"][field_path] = prov
                        # Restore the user's explicit value into the canonical structure
                        parts = field_path.split(".")
                        target = final_output
                        for part in parts[:-1]:
                            if part not in target or not isinstance(target[part], dict):
                                target[part] = {}
                            target = target[part]
                        target[parts[-1]] = prov.get("current_user_value")

            inv.current_data = final_output
            inv.status = "READY_FOR_REVIEW"
            if final_output.get("product_batch", {}).get("batch_number"):
                inv.batch_number = final_output["product_batch"]["batch_number"]
            if final_output.get("product_batch", {}).get("api_name"):
                inv.api_name = final_output["product_batch"]["api_name"]
            if final_output.get("investigation_title"):
                inv.investigation_title = final_output["investigation_title"]

        db.commit()
        logger.info(f"Analysis run {run_id} completed successfully for investigation {inv_id}")

    except Exception as e:
        logger.error(f"Analysis run {run_id} failed with error: {str(e)}")
        try:
            run_record = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
            if run_record:
                run_record.status = "FAILED"
                run_record.error_message = str(e)
                run_record.completion_time = datetime.utcnow()
                db.commit()
        except:
            pass
    finally:
        db.close()

def reconcile_orphaned_analysis_runs():
    """Identifies and marks any analysis runs left in PROCESSING status during unexpected process termination."""
    from backend.app.database.session import SessionLocal
    db = SessionLocal()
    try:
        orphaned = db.query(AnalysisRun).filter(AnalysisRun.status == "PROCESSING").all()
        for r in orphaned:
            r.status = "INTERRUPTED"
            r.error_message = "Execution interrupted by server/container restart. Please re-trigger analysis."
            r.completion_time = datetime.utcnow()
        if orphaned:
            db.commit()
            logger.info(f"Reconciled {len(orphaned)} orphaned analysis run(s) left from prior server process.")
    except Exception as e:
        logger.warning(f"Error checking orphaned analysis runs: {e}")
    finally:
        db.close()

@router.post("/api/investigations/{inv_id}/analysis-runs")
def trigger_analysis(
    inv_id: str,
    background_tasks: BackgroundTasks,
    document_id: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if not document_id:
        doc = db.query(SourceDocument).filter(SourceDocument.investigation_id == inv_id).order_by(SourceDocument.uploaded_at.desc()).first()
        if not doc:
            raise HTTPException(status_code=400, detail="No source document found for this investigation")
        document_id = doc.id

    run_id = str(uuid.uuid4())
    run_record = AnalysisRun(
        id=run_id,
        investigation_id=inv_id,
        provider="Groq" if settings.APP_MODE == "normal" else "Simulated Pharma Engine",
        model_id=settings.GROQ_PRIMARY_MODEL if settings.APP_MODE == "normal" else "deterministic-precomputed",
        status="QUEUED",
        current_stage="INITIALIZING",
        progress_percentage=5
    )
    db.add(run_record)
    inv.status = "ANALYZING"
    db.commit()

    background_tasks.add_task(run_rca_workflow_async, run_id, inv_id, document_id)

    return {
        "run_id": run_id,
        "investigation_id": inv_id,
        "status": "QUEUED",
        "message": "Analysis initiated. Poll status at /api/investigations/{id}/analysis-runs/{run_id}"
    }

@router.get("/api/investigations/{inv_id}/analysis-runs/{run_id}")
def get_analysis_run_status(inv_id: str, run_id: str, db: Session = Depends(get_db)):
    run_record = db.query(AnalysisRun).filter(AnalysisRun.id == run_id).first()
    if not run_record:
        raise HTTPException(status_code=404, detail="Analysis run not found")

    return {
        "run_id": run_record.id,
        "investigation_id": run_record.investigation_id,
        "status": run_record.status,
        "current_stage": run_record.current_stage,
        "progress_percentage": run_record.progress_percentage,
        "provider": run_record.provider,
        "model_id": run_record.model_id,
        "fallback_used": run_record.fallback_used,
        "fallback_reason": run_record.fallback_reason,
        "error_message": run_record.error_message,
        "structured_output": run_record.structured_output,
        "start_time": run_record.start_time.isoformat() if run_record.start_time else None,
        "completion_time": run_record.completion_time.isoformat() if run_record.completion_time else None
    }

# --- Human Review, Field Editing, and Persistence ---

@router.patch("/api/investigations/{inv_id}")
def update_investigation_fields(
    inv_id: str,
    payload: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Saves inline edits with user provenance tracking.
    Marks edited fields as `is_user_modified=True`.
    """
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    import copy
    current_data = copy.deepcopy(inv.current_data or {})
    field_provenances = current_data.get("field_provenances") or {}

    for field_path, new_value in payload.items():
        # Update field in data hierarchy
        parts = field_path.split(".")
        target = current_data
        for part in parts[:-1]:
            if part not in target or not isinstance(target[part], dict):
                target[part] = {}
            target = target[part]
        target[parts[-1]] = new_value

        # Update provenance
        orig_val = field_provenances.get(field_path, {}).get("original_ai_value")
        field_provenances[field_path] = {
            "field_path": field_path,
            "original_ai_value": orig_val if orig_val is not None else new_value,
            "current_user_value": new_value,
            "is_user_modified": True,
            "provenance": "USER_EDITED",
            "last_modified_at": datetime.utcnow().isoformat()
        }

    current_data["field_provenances"] = field_provenances
    inv.current_data = current_data
    flag_modified(inv, "current_data")
    inv.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(inv)

    return {"status": "updated", "investigation_id": inv_id, "current_data": inv.current_data}

@router.post("/api/investigations/{inv_id}/review-decisions")
def record_review_decision(
    inv_id: str,
    decision_payload: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """
    Records human accept/reject decisions for hypotheses and CAPAs.
    decision_payload structure:
    {
      "reviewer_name": "Dr. Sarah Jenkins",
      "reviewer_role": "QA Senior Director",
      "decision": "ACCEPTED_ALL" | "PARTIAL_MODIFICATIONS" | "REJECTED",
      "comments": "Reviewed batch chromatography data and validated root cause.",
      "hypotheses_decisions": { "hyp-014-01": "ACCEPTED", "hyp-014-02": "REJECTED" },
      "capa_decisions": { "capa-014-01": "ACCEPTED" }
    }
    """
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    current_data = inv.current_data or {}
    hyp_decisions = decision_payload.get("hypotheses_decisions", {})
    capa_decisions = decision_payload.get("capa_decisions", {})

    # Update hypotheses statuses
    for hyp in current_data.get("root_cause_hypotheses", []):
        h_id = hyp.get("hypothesis_id")
        if h_id in hyp_decisions:
            hyp["human_review_status"] = hyp_decisions[h_id]

    # Update CAPA statuses
    for capa in current_data.get("capa_recommendations", []):
        c_id = capa.get("capa_id")
        if c_id in capa_decisions:
            capa["review_status"] = capa_decisions[c_id]

    inv.current_data = current_data
    inv.status = "REVIEWED"
    inv.updated_at = datetime.utcnow()

    # Record in audit trail
    history_entry = ReviewHistory(
        id=str(uuid.uuid4()),
        investigation_id=inv_id,
        reviewer_name=decision_payload.get("reviewer_name", "Quality Analyst"),
        reviewer_role=decision_payload.get("reviewer_role", "Quality Assurance Investigator"),
        review_decision=decision_payload.get("decision", "REVIEWED"),
        comments=decision_payload.get("comments", "Quality review confirmed"),
        modified_fields=decision_payload
    )
    db.add(history_entry)
    db.commit()

    return {
        "status": "decision_recorded",
        "investigation_status": inv.status,
        "review_id": history_entry.id
    }

@router.post("/api/investigations/{inv_id}/save")
def save_investigation(
    inv_id: str,
    save_payload: Optional[Dict[str, Any]] = None,
    db: Session = Depends(get_db)
):
    inv = db.query(Investigation).filter(Investigation.id == inv_id).first()
    if not inv:
        raise HTTPException(status_code=404, detail="Investigation not found")

    if save_payload and "current_data" in save_payload:
        inv.current_data = save_payload["current_data"]
        flag_modified(inv, "current_data")
        cd = save_payload["current_data"]
        if cd.get("investigation_title"):
            inv.investigation_title = cd["investigation_title"]
        if cd.get("product_batch", {}).get("batch_number"):
            inv.batch_number = cd["product_batch"]["batch_number"]
        if cd.get("product_batch", {}).get("api_name"):
            inv.api_name = cd["product_batch"]["api_name"]

    inv.updated_at = datetime.utcnow()
    db.commit()
    return {"status": "saved", "investigation_id": inv_id, "updated_at": inv.updated_at.isoformat()}

@router.get("/api/investigations/{inv_id}/history")
def get_review_history(inv_id: str, db: Session = Depends(get_db)):
    history = db.query(ReviewHistory).filter(ReviewHistory.investigation_id == inv_id).order_by(ReviewHistory.review_timestamp.desc()).all()
    return [
        {
            "id": h.id,
            "reviewer_name": h.reviewer_name,
            "reviewer_role": h.reviewer_role,
            "decision": h.review_decision,
            "comments": h.comments,
            "timestamp": h.review_timestamp.isoformat()
        } for h in history
    ]
