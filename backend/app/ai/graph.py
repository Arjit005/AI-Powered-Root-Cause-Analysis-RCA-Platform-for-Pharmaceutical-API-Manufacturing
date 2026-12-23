"""
LangGraph Controlled Investigation Workflow.
8-Node State Machine for Pharmaceutical Root Cause Analysis.
"""
from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from backend.app.schemas.canonical import StructuredInvestigationOutput
from backend.app.ai.llm_gateway import LLMGatewayService
import logging

logger = logging.getLogger(__name__)

class RCAState(TypedDict):
    investigation_id: str
    document_id: str
    filename: str
    raw_text: str
    pages: List[Dict[str, Any]]
    chunks: List[Dict[str, Any]]
    consolidated_facts: str
    final_output: Optional[Dict[str, Any]]
    run_metadata: Dict[str, Any]
    current_stage: str
    progress_percentage: int
    error: Optional[str]

# --- LangGraph Nodes ---

def node_document_ingestion(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 1: document_ingestion")
    pages = state.get("pages", [])
    total_chars = sum(len(p.get("text", "")) for p in pages)
    doc_ids = list({p.get("document_id") for p in pages if p.get("document_id")})
    return {
        "current_stage": "DOCUMENT_INGESTION_COMPLETE",
        "progress_percentage": 15,
        "run_metadata": {
            **state.get("run_metadata", {}), 
            "total_pages": len(pages), 
            "total_chars": total_chars,
            "total_attached_documents": len(doc_ids) if doc_ids else 1
        }
    }

def node_incident_extraction(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 2: incident_extraction across all attached documents")
    pages = state.get("pages", [])
    consolidated_sections = []
    for p in pages:
        doc_label = p.get("filename", "Source Document")
        doc_id = p.get("document_id", "")
        page_num = p.get("page_number", 1)
        header = f"=== DOCUMENT: {doc_label} (ID: {doc_id}) | PAGE {page_num} ==="
        consolidated_sections.append(f"{header}\n{p.get('text', '')}")
    consolidated = "\n\n".join(consolidated_sections)
    return {
        "current_stage": "INCIDENT_EXTRACTION",
        "consolidated_facts": consolidated,
        "progress_percentage": 30
    }

def node_schema_validation(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 3: schema_validation")
    facts = state.get("consolidated_facts", "")
    if not facts or len(facts.strip()) < 10:
        return {
            "error": "No meaningful document text available for analysis.",
            "current_stage": "FAILED",
            "progress_percentage": 30
        }
    return {
        "current_stage": "SCHEMA_VALIDATED",
        "progress_percentage": 40
    }

def node_evidence_assessment(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 4: evidence_assessment")
    facts_lower = state.get("consolidated_facts", "").lower()
    signal_keywords = [
        "batch", "lot", "impurity", "oos", "specification",
        "temperature", "hplc", "chromatogram", "reactor", "calibration",
        "deviation", "yield", "moisture", "ph", "crystallization",
    ]
    matched_signals = [kw for kw in signal_keywords if kw in facts_lower]
    evidence_density = round(len(matched_signals) / len(signal_keywords), 2)
    return {
        "current_stage": "EVIDENCE_ASSESSED",
        "progress_percentage": 50,
        "run_metadata": {
            **state.get("run_metadata", {}),
            "evidence_signals_found": matched_signals,
            "evidence_density_score": evidence_density,
        },
    }

def node_missing_information_detection(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 5: missing_information_detection")
    facts_lower = state.get("consolidated_facts", "").lower()
    required_gmp_elements = {
        "batch_reference": ["batch", "lot"],
        "specification_limit": ["limit", "spec", "specification", "oos"],
        "analytical_evidence": ["hplc", "assay", "chromatogram", "test", "result"],
        "equipment_context": ["reactor", "equipment", "vessel", "instrument", "sensor"],
    }
    missing_elements = [
        label for label, terms in required_gmp_elements.items()
        if not any(term in facts_lower for term in terms)
    ]
    return {
        "current_stage": "MISSING_INFO_DETECTED",
        "progress_percentage": 60,
        "run_metadata": {
            **state.get("run_metadata", {}),
            "missing_gmp_elements": missing_elements,
        },
    }

def node_investigation_method_selection(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 6: investigation_method_selection")
    # Both 5 Whys and Fishbone (6Ms) are required for comprehensive ICH Q7/Q9 investigations
    methods = ["five_whys", "fishbone_6m"]
    if state.get("run_metadata", {}).get("missing_gmp_elements"):
        methods.append("gap_follow_up_checklist")
    return {
        "current_stage": "METHODS_SELECTED",
        "progress_percentage": 70,
        "run_metadata": {
            **state.get("run_metadata", {}),
            "selected_methods": methods,
        },
    }

def node_root_cause_analysis(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 7: root_cause_analysis via LLM Gateway")
    facts = state.get("consolidated_facts", "")
    doc_id = state.get("document_id", "doc-001")
    filename = state.get("filename", "Investigation.pdf")

    structured_output, metadata = LLMGatewayService.execute_rca_pipeline(
        dossier_text=facts,
        document_id=doc_id,
        filename=filename
    )

    return {
        "final_output": structured_output.model_dump(),
        "run_metadata": {**state.get("run_metadata", {}), **metadata},
        "current_stage": "RCA_ANALYSIS_COMPLETE",
        "progress_percentage": 90
    }

def node_capa_and_final_validation(state: RCAState) -> Dict[str, Any]:
    logger.info("Executing Node 8: capa_generation and final validation")
    final_output = state.get("final_output")
    if not final_output:
        return {
            "error": "Final RCA output missing.",
            "current_stage": "FAILED",
            "progress_percentage": 90
        }

    # Verify structural completeness of all core pharmaceutical analysis sections
    whys = final_output.get("five_whys", [])
    fishbone_factors = final_output.get("fishbone", {}).get("factors", [])
    hypotheses = final_output.get("root_cause_hypotheses", [])
    capas = final_output.get("capa_recommendations", [])

    if not whys or not fishbone_factors or not hypotheses or not capas:
        missing_sections = []
        if not whys: missing_sections.append("Five Whys")
        if not fishbone_factors: missing_sections.append("Fishbone (6Ms)")
        if not hypotheses: missing_sections.append("Root Cause Hypotheses")
        if not capas: missing_sections.append("CAPA Recommendations")
        return {
            "error": f"Incomplete analysis: sections missing or empty: {', '.join(missing_sections)}.",
            "current_stage": "FAILED",
            "progress_percentage": 90
        }

    return {
        "current_stage": "COMPLETED",
        "progress_percentage": 100
    }

# --- Build LangGraph Pipeline with Strict Failure Routing ---

def route_on_error(state: RCAState) -> str:
    """Routes execution to END if any stage returned an error, preventing silent failures."""
    if state.get("error") or state.get("current_stage") == "FAILED":
        return "failed"
    return "proceed"

def build_rca_graph():
    builder = StateGraph(RCAState)

    builder.add_node("document_ingestion", node_document_ingestion)
    builder.add_node("incident_extraction", node_incident_extraction)
    builder.add_node("schema_validation", node_schema_validation)
    builder.add_node("evidence_assessment", node_evidence_assessment)
    builder.add_node("missing_information_detection", node_missing_information_detection)
    builder.add_node("investigation_method_selection", node_investigation_method_selection)
    builder.add_node("root_cause_analysis", node_root_cause_analysis)
    builder.add_node("capa_and_final_validation", node_capa_and_final_validation)

    # Edge connections with conditional failure handling
    builder.set_entry_point("document_ingestion")
    builder.add_edge("document_ingestion", "incident_extraction")
    builder.add_edge("incident_extraction", "schema_validation")
    
    builder.add_conditional_edges(
        "schema_validation",
        route_on_error,
        {
            "proceed": "evidence_assessment",
            "failed": END
        }
    )
    
    builder.add_edge("evidence_assessment", "missing_information_detection")
    builder.add_edge("missing_information_detection", "investigation_method_selection")
    builder.add_edge("investigation_method_selection", "root_cause_analysis")
    
    builder.add_conditional_edges(
        "root_cause_analysis",
        route_on_error,
        {
            "proceed": "capa_and_final_validation",
            "failed": END
        }
    )
    
    builder.add_edge("capa_and_final_validation", END)

    return builder.compile()

rca_graph = build_rca_graph()
