"""
SQLAlchemy ORM Models for Pharmaceutical RCA Platform.
Dialect-neutral: fully compatible with both Neon PostgreSQL and SQLite.
"""
from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.types import JSON
from sqlalchemy.orm import relationship
from backend.app.database.session import Base
from datetime import datetime
import uuid

def generate_uuid() -> str:
    return str(uuid.uuid4())

class Investigation(Base):
    __tablename__ = "investigations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    investigation_title = Column(String(255), nullable=False, default="Untitled RCA Investigation")
    investigation_id_display = Column(String(64), nullable=True)  # e.g., INV-2026-001
    api_name = Column(String(128), nullable=True)
    batch_number = Column(String(64), nullable=True)
    status = Column(String(32), default="DRAFT", nullable=False)  # DRAFT, ANALYZING, READY_FOR_REVIEW, REVIEWED
    
    # Active latest structured state (Canonical StructuredInvestigationOutput serialized)
    current_data = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    documents = relationship("SourceDocument", back_populates="investigation", cascade="all, delete-orphan")
    analysis_runs = relationship("AnalysisRun", back_populates="investigation", cascade="all, delete-orphan")
    review_history = relationship("ReviewHistory", back_populates="investigation", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_investigation_batch", "batch_number"),
        Index("idx_investigation_status", "status"),
    )

class SourceDocument(BaseModel if False else Base):
    __tablename__ = "source_documents"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(32), nullable=False)  # pdf, text, email
    file_size_bytes = Column(Integer, default=0)
    content_hash = Column(String(64), nullable=True)
    total_pages = Column(Integer, default=1)
    is_scanned_ocr = Column(Boolean, default=False)
    raw_content = Column(Text, nullable=True)  # Used for text/email input
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    investigation = relationship("Investigation", back_populates="documents")
    pages = relationship("DocumentPage", back_populates="document", cascade="all, delete-orphan")

class DocumentPage(Base):
    __tablename__ = "document_pages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    document_id = Column(String(36), ForeignKey("source_documents.id", ondelete="CASCADE"), nullable=False)
    page_number = Column(Integer, nullable=False)
    extracted_text = Column(Text, nullable=False)
    is_ocr = Column(Boolean, default=False)
    char_count = Column(Integer, default=0)

    document = relationship("SourceDocument", back_populates="pages")

    __table_args__ = (
        Index("idx_doc_page", "document_id", "page_number"),
    )

class AnalysisRun(Base):
    __tablename__ = "analysis_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)
    provider = Column(String(64), nullable=False)
    model_id = Column(String(128), nullable=False)
    status = Column(String(32), default="QUEUED", nullable=False)  # QUEUED, PROCESSING, COMPLETED, FAILED
    current_stage = Column(String(64), default="QUEUED", nullable=False)
    progress_percentage = Column(Integer, default=0, nullable=False)
    fallback_used = Column(Boolean, default=False)
    fallback_reason = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Store intermediate & final structured output
    stage_results = Column(JSON, nullable=True)
    structured_output = Column(JSON, nullable=True)
    token_usage = Column(JSON, nullable=True)

    start_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    completion_time = Column(DateTime, nullable=True)

    investigation = relationship("Investigation", back_populates="analysis_runs")

    __table_args__ = (
        Index("idx_run_investigation", "investigation_id"),
        Index("idx_run_status", "status"),
    )

class ReviewHistory(Base):
    __tablename__ = "review_history"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    investigation_id = Column(String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False)
    run_id = Column(String(36), nullable=True)
    reviewer_name = Column(String(128), nullable=False)
    reviewer_role = Column(String(128), nullable=False, default="Quality Assurance Investigator")
    review_decision = Column(String(32), nullable=False)  # SAVED_DRAFT, ACCEPTED_ALL, REJECTED, PARTIAL_MODIFICATIONS
    comments = Column(Text, nullable=True)
    modified_fields = Column(JSON, nullable=True)
    review_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    investigation = relationship("Investigation", back_populates="review_history")
