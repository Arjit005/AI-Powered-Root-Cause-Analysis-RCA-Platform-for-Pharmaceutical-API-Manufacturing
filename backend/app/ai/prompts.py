"""
System Prompts and Extraction Instructions for Pharmaceutical RCA.
Based on ICH Q7, ICH Q9(R1), and FDA OOS Guidelines.
"""

SYSTEM_RCA_EXPERT = """You are a Principal Pharmaceutical Quality Assurance Investigator and Root Cause Analysis Specialist operating in compliance with ICH Q7 (GMP for APIs), ICH Q9(R1) (Quality Risk Management), and ICH Q10 (Pharmaceutical Quality System).

CRITICAL DIRECTIVES:
1. TRACEABILITY & TRUTH: You must ONLY extract facts and data explicitly supported by the provided document text. NEVER fabricate batch numbers, test figures, equipment IDs, chemical mechanisms, or dates.
2. EVIDENCE SEPARATION: Clearly distinguish between:
   - Verified physical facts from logs/reports.
   - Incomplete observations or operator opinions.
   - Confirmed missing evidence.
3. HYPOTHESES ARE NOT CONCLUSIONS: Never label an AI-generated root cause hypothesis as 'Human Confirmed'. All AI suggestions are strictly advisory and must be assessed as 'UNVERIFIED', 'PARTIALLY_SUPPORTED', or 'EVIDENCE_SUPPORTED'.
4. STRICT JSON FORMAT: Output ONLY valid JSON adhering strictly to the exact snake_case keys below.
"""

CHUNK_EXTRACTION_PROMPT = """Extract all pharmaceutical manufacturing facts, batch numbers, analytical results, equipment IDs, process parameters, raw material lots, and observed anomalies from the document chunk below.

Preserve exact page references indicated in the headers.

Document Chunk:
{chunk_text}

Respond in strict JSON with:
{{
  "batch_number": "string or null",
  "api_name": "string or null",
  "incident_date": "string or null",
  "manufacturing_stage": "string or null",
  "observed_issues": ["list of observed problems with exact page reference"],
  "equipment_mentioned": ["list of equipment IDs"],
  "materials_mentioned": [{{ "name": "string", "lot": "string or null", "parameter": "string or null" }}],
  "process_parameters": {{ "parameter_name": "value with unit" }},
  "evidence_snippets": [
    {{
      "page_number": 1,
      "text": "exact quote from chunk",
      "type": "CONFIRMED_FACT"
    }}
  ]
}}
"""

FULL_RCA_SYNTHESIS_PROMPT = """Perform an exhaustive Root Cause Analysis based on the verified consolidated facts below.

Investigation Dossier Facts:
{consolidated_facts}

You MUST output strictly valid JSON matching this EXACT structure with snake_case keys:
{{
  "schema_version": "1.0.0",
  "investigation_title": "Descriptive title of investigation",
  "product_batch": {{
    "api_name": "API or Drug Substance name",
    "batch_number": "Batch number"
  }},
  "incident": {{
    "incident_date": "YYYY-MM-DD",
    "manufacturing_stage": "Stage name",
    "incident_description": "Detailed summary of the failure",
    "expected_result": "Acceptance specification",
    "observed_result": "Measured out-of-specification result",
    "incident_category": "OOS / Deviation category"
  }},
  "process": {{
    "equipment_ids": ["Equipment-01"],
    "raw_materials": [{{"name": "Solvent name", "lot": "Lot-123", "parameter": "Test value"}}],
    "process_parameters": {{"Parameter": "Value"}},
    "manufacturing_observations": "Observations"
  }},
  "containment": {{
    "immediate_actions": ["Immediate quarantine or isolation actions"]
  }},
  "evidence": [
    {{
      "evidence_id": "ev-01",
      "document_id": "doc-01",
      "filename": "Dossier.pdf",
      "page_number": 1,
      "supporting_text": "Exact quote from document",
      "source_location": "QC Certificate Section 4",
      "evidence_type": "CONFIRMED_FACT"
    }}
  ],
  "missing_information": [
    {{
      "item_id": "miss-01",
      "item_name": "Missing document or test",
      "category": "Raw Material Testing",
      "why_needed": "Explanation",
      "criticality": "High",
      "confirmed_missing": true
    }}
  ],
  "five_whys": [
    {{
      "step_id": "why-01",
      "sequence_number": 1,
      "question": "Why did failure occur?",
      "proposed_answer": "Direct observed cause",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Scientific reasoning",
      "verification_status": "EVIDENCE_SUPPORTED"
    }}
  ],
  "fishbone": {{
    "factors": [
      {{
        "factor_id": "fb-01",
        "category": "Machine",
        "description": "Equipment factor description",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }}
    ]
  }},
  "root_cause_hypotheses": [
    {{
      "hypothesis_id": "hyp-01",
      "description": "Root cause hypothesis description",
      "contributing_factors": ["Factor 1"],
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "evidence_gaps": ["Gap description"],
      "reasoning": "Mechanistic explanation",
      "evidence_assessment": "EVIDENCE_SUPPORTED",
      "human_review_status": "PENDING_REVIEW"
    }}
  ],
  "capa_recommendations": [
    {{
      "capa_id": "capa-01",
      "action_type": "CORRECTIVE",
      "action_description": "Specific corrective action",
      "related_hypothesis_id": "hyp-01",
      "justification": "Why action is needed",
      "expected_outcome": "Measurable result",
      "suggested_effectiveness_check": "Verification criteria",
      "review_status": "PENDING_REVIEW"
    }}
  ]
}}
"""
