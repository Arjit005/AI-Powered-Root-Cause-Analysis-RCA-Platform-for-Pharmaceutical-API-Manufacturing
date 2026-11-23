# AI ORCHESTRATION & EVIDENCE TRACEABILITY
## Pharmaceutical Root Cause Analysis (RCA) Pipeline

---

### 1. The 10-Node LangGraph State Machine
```
[document_ingestion] 
       │
       ▼
[incident_extraction]
       │
       ▼
[schema_validation] ── (Fail) ──> [Graceful Halt]
       │ (Pass)
       ▼
[evidence_assessment]
       │
       ▼
[missing_information_detection]
       │
       ▼
[investigation_method_selection]
       │
       ▼
[root_cause_analysis (5 Whys & Fishbone)]
       │
       ▼
[capa_and_final_validation]
       │
       ▼
[State Persistence & Ready for QA Review]
```

---

### 2. Evidence Grounding & Traceability
- **Direct Citation**: Every finding links to `evidence_id`, `page_number`, `supporting_text`, and `source_location`.
- **Evidence Status Typology**:
  - `CONFIRMED_FACT`: Verifiable reading or direct quote from a laboratory certificate or DCS temperature log.
  - `INTERPRETATION`: Analyst deduction or shift handover observation requiring cross-check.
  - `UNVERIFIED_HYPOTHESIS`: Working assumption that has not been corroborated by physical records.
  - `MISSING_RECORD`: Document or test explicitly noted as absent from the dossier.
- **Cross-Panel Highlighting**: Clicking an evidence ID in the Center Panel jumps directly to the corresponding page in the Left Panel and highlights the relevant snippet.

---

### 3. Missing Information Detection (ICH Q7 Compliance)
Automated scanning identifies information gaps critical for batch disposition:
- Absence of Raw Material Certificate of Analysis (CoA) moisture values.
- Absence of preventive maintenance and stroke-calibration logs for critical control valves (e.g. CV-12).
- Cleanroom HVAC environmental logs (differential pressure, humidity).

---

### 4. Human-in-the-Loop & Provenance Guardrails
- **Regulatory Principle**: Model-generated root causes are ALWAYS advisory. The system marks them `PENDING_REVIEW` until an authorized QA Analyst formally selects `ACCEPT` or `REJECT`.
- **User-Edit Preservation**: Modifying any field sets `is_user_modified: true` and `provenance: "USER_EDITED"`. Subsequent AI re-analysis runs will NEVER overwrite user-edited fields.
