"""
Canonical Data Contracts for Pharmaceutical AI-Powered RCA Platform.
Single Source of Truth across AI extraction, backend services, database, and UI.
"""
from enum import Enum
from typing import List, Optional, Dict, Any, Generic, TypeVar
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

T = TypeVar("T")

class ProvenanceType(str, Enum):
    AI_EXTRACTED = "AI_EXTRACTED"
    USER_EDITED = "USER_EDITED"
    MANUALLY_SUPPLIED = "MANUALLY_SUPPLIED"
    NOT_FOUND = "NOT_FOUND"

class ExtractionStatus(str, Enum):
    EXTRACTED = "EXTRACTED"
    AMBIGUOUS = "AMBIGUOUS"
    NOT_FOUND = "NOT_FOUND"
    REQUIRES_USER_INPUT = "REQUIRES_USER_INPUT"

class EvidenceStatus(str, Enum):
    CONFIRMED_FACT = "CONFIRMED_FACT"
    INTERPRETATION = "INTERPRETATION"
    UNVERIFIED_HYPOTHESIS = "UNVERIFIED_HYPOTHESIS"
    MISSING_RECORD = "MISSING_RECORD"

class VerificationStatus(str, Enum):
    UNVERIFIED = "UNVERIFIED"
    PARTIALLY_SUPPORTED = "PARTIALLY_SUPPORTED"
    EVIDENCE_SUPPORTED = "EVIDENCE_SUPPORTED"
    CONTRADICTED = "CONTRADICTED"

class HumanReviewStatus(str, Enum):
    PENDING_REVIEW = "PENDING_REVIEW"
    ACCEPTED = "ACCEPTED"
    REJECTED = "REJECTED"
    MODIFIED = "MODIFIED"

class CAPAType(str, Enum):
    CORRECTIVE = "CORRECTIVE"
    PREVENTIVE = "PREVENTIVE"

class FishboneCategory(str, Enum):
    MACHINE = "Machine"
    MATERIAL = "Material"
    METHOD = "Method"
    MANPOWER = "Manpower"
    MEASUREMENT = "Measurement"
    ENVIRONMENT = "Environment"

class FieldProvenance(BaseModel):
    field_path: str
    original_ai_value: Optional[Any] = None
    current_user_value: Optional[Any] = None
    is_user_modified: bool = False
    provenance: ProvenanceType = ProvenanceType.AI_EXTRACTED
    extraction_status: ExtractionStatus = ExtractionStatus.EXTRACTED
    evidence_ids: List[str] = Field(default_factory=list)
    uncertainty_note: Optional[str] = None
    last_modified_at: datetime = Field(default_factory=datetime.utcnow)

class EvidenceItem(BaseModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    filename: str
    page_number: int
    supporting_text: str
    source_location: Optional[str] = None
    content_hash: Optional[str] = None
    evidence_type: EvidenceStatus = EvidenceStatus.CONFIRMED_FACT

class MissingInformationItem(BaseModel):
    item_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    item_name: str
    category: str
    why_needed: str
    criticality: str = "High"  # High, Medium, Low
    confirmed_missing: bool = False

class ProductBatchInfo(BaseModel):
    api_name: Optional[str] = None
    batch_number: Optional[str] = None

class IncidentDetails(BaseModel):
    incident_date: Optional[str] = None
    manufacturing_stage: Optional[str] = None
    incident_description: Optional[str] = None
    expected_result: Optional[str] = None
    observed_result: Optional[str] = None
    incident_category: Optional[str] = None

class ProcessInformation(BaseModel):
    equipment_ids: List[str] = Field(default_factory=list)
    raw_materials: List[Dict[str, Any]] = Field(default_factory=list)
    process_parameters: Dict[str, Any] = Field(default_factory=dict)
    manufacturing_observations: Optional[str] = None

class ContainmentActions(BaseModel):
    immediate_actions: List[str] = Field(default_factory=list)

class FiveWhysStep(BaseModel):
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sequence_number: int
    question: str
    proposed_answer: str
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    contradicting_evidence_ids: List[str] = Field(default_factory=list)
    reasoning: Optional[str] = None
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED

class FishboneFactor(BaseModel):
    factor_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: FishboneCategory
    description: str
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED

class FishboneAnalysis(BaseModel):
    factors: List[FishboneFactor] = Field(default_factory=list)

class RootCauseHypothesis(BaseModel):
    hypothesis_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    description: str
    contributing_factors: List[str] = Field(default_factory=list)
    supporting_evidence_ids: List[str] = Field(default_factory=list)
    contradicting_evidence_ids: List[str] = Field(default_factory=list)
    evidence_gaps: List[str] = Field(default_factory=list)
    reasoning: str
    evidence_assessment: VerificationStatus = VerificationStatus.PARTIALLY_SUPPORTED
    human_review_status: HumanReviewStatus = HumanReviewStatus.PENDING_REVIEW
    analyst_comments: Optional[str] = None

class CAPAAction(BaseModel):
    capa_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    action_type: CAPAType
    action_description: str
    related_hypothesis_id: Optional[str] = None
    justification: str
    expected_outcome: str
    suggested_effectiveness_check: str
    assigned_owner: Optional[str] = Field(default=None, description="Owner unassigned until explicitly assigned by QA lead")
    target_completion_date: Optional[str] = Field(default=None, description="Deadline unassigned until confirmed by QA lead")
    review_status: HumanReviewStatus = HumanReviewStatus.PENDING_REVIEW

class StructuredInvestigationOutput(BaseModel):
    schema_version: str = "1.0.0"
    investigation_title: str
    product_batch: ProductBatchInfo = Field(default_factory=ProductBatchInfo)
    incident: IncidentDetails = Field(default_factory=IncidentDetails)
    process: ProcessInformation = Field(default_factory=ProcessInformation)
    containment: ContainmentActions = Field(default_factory=ContainmentActions)
    evidence: List[EvidenceItem] = Field(default_factory=list)
    missing_information: List[MissingInformationItem] = Field(default_factory=list)
    five_whys: List[FiveWhysStep] = Field(default_factory=list)
    fishbone: FishboneAnalysis = Field(default_factory=FishboneAnalysis)
    root_cause_hypotheses: List[RootCauseHypothesis] = Field(default_factory=list)
    capa_recommendations: List[CAPAAction] = Field(default_factory=list)
    field_provenances: Dict[str, FieldProvenance] = Field(default_factory=dict)

class AnalysisRunMetadata(BaseModel):
    run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    investigation_id: str
    input_content_hash: str
    provider: str
    model_id: str
    status: str = "QUEUED"  # QUEUED, PROCESSING, COMPLETED, FAILED
    current_stage: str = "INITIALIZING"
    progress_percentage: int = 0
    fallback_used: bool = False
    fallback_reason: Optional[str] = None
    start_time: datetime = Field(default_factory=datetime.utcnow)
    completion_time: Optional[datetime] = None
    token_usage: Optional[Dict[str, int]] = None
    error_message: Optional[str] = None
