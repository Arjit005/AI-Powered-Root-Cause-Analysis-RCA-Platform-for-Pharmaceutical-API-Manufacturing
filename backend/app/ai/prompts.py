"""
System Prompts and Extraction Instructions for Pharmaceutical RCA.
Based on ICH Q7, ICH Q9(R1), and FDA OOS Guidelines.
"""

SYSTEM_RCA_EXPERT = """You are a Principal Pharmaceutical Quality Assurance Investigator and Root Cause Analysis Specialist operating in compliance with ICH Q7 (GMP for APIs), ICH Q9(R1) (Quality Risk Management), and FDA OOS Guidelines.

CRITICAL DIRECTIVES:
1. TRACEABILITY & TRUTH: You must ONLY extract facts and data explicitly supported by the provided document text. NEVER fabricate batch numbers, test figures, equipment IDs, chemical mechanisms, or dates.
2. EVIDENCE SEPARATION: Clearly distinguish between verified physical facts from reports/logs, incomplete observations, and confirmed missing evidence.
3. HYPOTHESES ARE NOT CONCLUSIONS: Never label an AI-generated root cause hypothesis as 'Human Confirmed'. All AI suggestions are strictly advisory and must be assessed as 'UNVERIFIED', 'PARTIALLY_SUPPORTED', or 'EVIDENCE_SUPPORTED'.
4. STRICT JSON FORMAT: Output ONLY valid JSON adhering strictly to the exact snake_case keys specified in the prompt. Do not wrap in markdown quotes if possible, output raw JSON.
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

FULL_RCA_SYNTHESIS_PROMPT = """Perform an exhaustive, compliant Pharmaceutical Root Cause Analysis (RCA) based on the verified consolidated facts below.

Investigation Dossier Facts:
{consolidated_facts}

MANDATORY GENERATION DIRECTIVES:
1. FIVE WHYS (Exhaustive 5 Levels):
   You MUST generate all FIVE (5) sequential levels (sequence_number: 1, 2, 3, 4, 5) drilling down progressively:
   - Level 1: Out-of-Specification or direct failure symptom (Why did the analytical assay or release test fail?).
   - Level 2: Immediate chemical/physical process anomaly (Why did the reaction or crystallization deviate?).
   - Level 3: Equipment, material, or direct operational mechanism (Why was off-spec solvent/reagent charged or why was equipment delayed?).
   - Level 4: Operational breakdown, training, or procedural vulnerability (Why was the deviation or bypass not detected/prevented?).
   - Level 5: Systemic root cause, Quality Management, preventative maintenance, or SOP deficiency (Why did system controls fail?).
   Each step MUST have: sequence_number, question, proposed_answer, supporting_evidence_ids, reasoning, verification_status.

2. FISHBONE ANALYSIS (Complete 6Ms):
   You MUST evaluate and provide factors across ALL SIX (6) categories:
   - Machine: Equipment, valves, reactors, seals, sensors, DCS/SCADA controls.
   - Material: Raw materials, solvents, reagents, packaging, moisture, specs.
   - Method: SOPs, batch records, crystallization curves, holding times.
   - Manpower: Operators, training, handovers, supervisor sign-offs.
   - Measurement: Sampling techniques, HPLC assays, Karl Fischer moisture methods, calibration.
   - Environment: Cleanroom conditions, humidity, inert nitrogen blankets, storage.
   Each factor MUST have: factor_id, category, description, supporting_evidence_ids, verification_status.

3. ROOT CAUSE HYPOTHESES (Evidence-Linked):
   You MUST formulate AT LEAST TWO (2) distinct, evidence-linked hypotheses:
   - Primary Root Cause Hypothesis: The central systemic mechanism (e.g., solvent moisture contamination combined with nitrogen purge bypass).
   - Secondary / Contributing Hypothesis: Equipment or operational delay (e.g., cooling valve seal hesitation extending high-temp holding).
   Each hypothesis MUST have: hypothesis_id, description, contributing_factors, supporting_evidence_ids, contradicting_evidence_ids, evidence_gaps, reasoning, evidence_assessment, human_review_status ("PENDING_REVIEW").

4. CAPA RECOMMENDATIONS (Corrective & Preventive):
   You MUST generate BOTH:
   - At least ONE (1) CORRECTIVE action (action_type: "CORRECTIVE"): Batch quarantine, re-testing, reject handling, or immediate containment.
   - At least TWO (2) PREVENTIVE actions (action_type: "PREVENTIVE"): SOP revision, pre-charging verification checklist, sensor calibration, preventive maintenance.
   Each action MUST have: capa_id, action_type ("CORRECTIVE" or "PREVENTIVE"), action_description, related_hypothesis_id, justification, expected_outcome, suggested_effectiveness_check, review_status ("PENDING_REVIEW").

OUTPUT JSON SCHEMA:
You MUST output ONLY a valid JSON object matching this structure:
{{
  "schema_version": "1.0.0",
  "investigation_title": "Descriptive investigation title",
  "product_batch": {{
    "api_name": "API or Drug Substance name",
    "batch_number": "Batch number"
  }},
  "incident": {{
    "incident_date": "YYYY-MM-DD",
    "manufacturing_stage": "Stage name",
    "incident_description": "Comprehensive summary of the defect/deviation",
    "expected_result": "Specification acceptance criteria",
    "observed_result": "Measured out-of-specification result",
    "incident_category": "Out of Specification (OOS)"
  }},
  "process": {{
    "equipment_ids": ["R-202", "CV-12"],
    "raw_materials": [{{"name": "Reagent name", "lot": "Lot number", "parameter": "Test parameter"}}],
    "process_parameters": {{"Parameter": "Value"}},
    "manufacturing_observations": "Observations from batch logs"
  }},
  "containment": {{
    "immediate_actions": ["Immediate quarantine of batch", "Isolation of affected raw material lot"]
  }},
  "evidence": [
    {{
      "evidence_id": "ev-01",
      "document_id": "doc-01",
      "filename": "Dossier.pdf",
      "page_number": 1,
      "supporting_text": "Exact quote from document",
      "source_location": "Report Section",
      "evidence_type": "CONFIRMED_FACT"
    }}
  ],
  "missing_information": [
    {{
      "item_id": "miss-01",
      "item_name": "Missing information item name",
      "category": "Raw Material Verification",
      "why_needed": "Explanation",
      "criticality": "High",
      "confirmed_missing": true
    }}
  ],
  "five_whys": [
    {{
      "step_id": "why-01",
      "sequence_number": 1,
      "question": "Why did Batch fail specification?",
      "proposed_answer": "Impurity-D exceeded release limit due to moisture-driven degradation.",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Scientific rationale",
      "verification_status": "EVIDENCE_SUPPORTED"
    }},
    {{
      "step_id": "why-02",
      "sequence_number": 2,
      "question": "Why was excessive moisture present in the reaction?",
      "proposed_answer": "Reagent Lot RM-4091 contained 0.42% moisture exceeding specification.",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Chemical degradation kinetics",
      "verification_status": "EVIDENCE_SUPPORTED"
    }},
    {{
      "step_id": "why-03",
      "sequence_number": 3,
      "question": "Why was off-spec solvent charged into reactor?",
      "proposed_answer": "Warehouse dispensing slip moisture results were not reconciled against reactor charging checklist.",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Operational transfer error",
      "verification_status": "EVIDENCE_SUPPORTED"
    }},
    {{
      "step_id": "why-04",
      "sequence_number": 4,
      "question": "Why did moisture build up without inert protection?",
      "proposed_answer": "Nitrogen purge header valve was left in cracked bypass during drum connection.",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Atmospheric exposure",
      "verification_status": "EVIDENCE_SUPPORTED"
    }},
    {{
      "step_id": "why-05",
      "sequence_number": 5,
      "question": "Why did systemic controls fail to prevent charging off-spec solvent and purge bypass?",
      "proposed_answer": "Absence of automated interlocking between raw material analytical release and reactor charging sequence.",
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "reasoning": "Quality management system gap",
      "verification_status": "EVIDENCE_SUPPORTED"
    }}
  ],
  "fishbone": {{
    "factors": [
      {{
        "factor_id": "fb-01",
        "category": "Machine",
        "description": "Reactor cooling valve CV-12 seal hesitation extending hold time.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }},
      {{
        "factor_id": "fb-02",
        "category": "Material",
        "description": "Reagent Lot RM-4091 moisture at 0.42% exceeding 0.05% limit.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }},
      {{
        "factor_id": "fb-03",
        "category": "Method",
        "description": "Pre-charging analytical verification not mandated in batch manufacturing record.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }},
      {{
        "factor_id": "fb-04",
        "category": "Manpower",
        "description": "Nitrogen purge header line left in cracked bypass during shift transfer.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }},
      {{
        "factor_id": "fb-05",
        "category": "Measurement",
        "description": "Karl Fischer moisture testing turnaround time delayed relative to dispensing.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }},
      {{
        "factor_id": "fb-06",
        "category": "Environment",
        "description": "Atmospheric humidity ingress due to purge bypass during solvent transfer.",
        "supporting_evidence_ids": ["ev-01"],
        "verification_status": "EVIDENCE_SUPPORTED"
      }}
    ]
  }},
  "root_cause_hypotheses": [
    {{
      "hypothesis_id": "hyp-01",
      "description": "Moisture-induced hydrolytic degradation of API-X intermediate triggered by off-spec solvent and purge bypass.",
      "contributing_factors": ["Reagent RM-4091 moisture at 0.42%", "Valve NV-04 nitrogen bypass"],
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "evidence_gaps": ["Pre-charge moisture testing on day of addition"],
      "reasoning": "Elevated moisture accelerates Impurity-D formation exponentially under elevated temperature.",
      "evidence_assessment": "EVIDENCE_SUPPORTED",
      "human_review_status": "PENDING_REVIEW"
    }},
    {{
      "hypothesis_id": "hyp-02",
      "description": "Cooling valve pneumatic hesitation prolonged high-temperature exposure during crystallization.",
      "contributing_factors": ["CV-12 seal resistance", "Holding time extended by 45 minutes at 65 C"],
      "supporting_evidence_ids": ["ev-01"],
      "contradicting_evidence_ids": [],
      "evidence_gaps": ["Valve maintenance logs for previous 6 months"],
      "reasoning": "Extended thermal residence time at 65 C provided kinetic drive for degradation pathway.",
      "evidence_assessment": "EVIDENCE_SUPPORTED",
      "human_review_status": "PENDING_REVIEW"
    }}
  ],
  "capa_recommendations": [
    {{
      "capa_id": "capa-01",
      "action_type": "CORRECTIVE",
      "action_description": "Quarantine Batch API-X-014 and initiate formal material review board OOS disposition.",
      "related_hypothesis_id": "hyp-01",
      "justification": "Immediate containment of non-conforming API batch in compliance with 21 CFR 211.165.",
      "expected_outcome": "Isolation of defective product from pharmaceutical supply chain.",
      "suggested_effectiveness_check": "100% inventory reconciliation in SAP ERP quarantine status.",
      "review_status": "PENDING_REVIEW"
    }},
    {{
      "capa_id": "capa-02",
      "action_type": "PREVENTIVE",
      "action_description": "Implement automated ERP interlock requiring passing KF moisture release before dispensing solvent lots.",
      "related_hypothesis_id": "hyp-01",
      "justification": "Prevents inadvertent dispensing and charging of non-conforming raw materials.",
      "expected_outcome": "Elimination of off-spec solvent charges.",
      "suggested_effectiveness_check": "Zero instances of unapproved raw material charges across next 20 production batches.",
      "review_status": "PENDING_REVIEW"
    }},
    {{
      "capa_id": "capa-03",
      "action_type": "PREVENTIVE",
      "action_description": "Perform preventive maintenance overhaul and pneumatic actuator replacement on reactor cooling valve CV-12.",
      "related_hypothesis_id": "hyp-02",
      "justification": "Ensures reproducible crystallization cooling ramp without pneumatic seal hesitation.",
      "expected_outcome": "Compliance with target crystallization cooling profile within +/- 5 minutes.",
      "suggested_effectiveness_check": "Post-PM loop calibration and verification of 5 consecutive batch cooling curves.",
      "review_status": "PENDING_REVIEW"
    }}
  ]
}}
"""
