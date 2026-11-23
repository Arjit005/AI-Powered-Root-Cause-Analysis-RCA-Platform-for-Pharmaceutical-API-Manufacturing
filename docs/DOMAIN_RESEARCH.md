# PHARMACEUTICAL DOMAIN RESEARCH
## Good Manufacturing Practice (GMP), Root Cause Analysis (RCA), and CAPA in Active Pharmaceutical Ingredient (API) Manufacturing

---

### 1. Regulatory Context & Authoritative Sources
This Root Cause Analysis (RCA) platform is architected around foundational international quality guidelines:
1. **ICH Q7 — Good Manufacturing Practice Guide for Active Pharmaceutical Ingredients**:
   - Mandates that any deviations from established procedures or specifications (Section 2.16, Section 11.12) must be documented, thoroughly investigated, and the root cause identified before batch release.
   - Requires systematic evaluation of batch manufacturing records (BMR), laboratory analytical records, equipment calibration and maintenance history, and environmental monitoring data.
2. **ICH Q9(R1) — Quality Risk Management (Step 4, 2023/2025)**:
   - Emphasizes risk-based decision making in deviation investigations.
   - Stresses subjective bias reduction and evidence-based risk prioritization in evaluating failure modes.
3. **ICH Q10 — Pharmaceutical Quality System (PQS)**:
   - Outlines the Corrective Action and Preventive Action (CAPA) system (Section 3.2.2).
   - Establishes that CAPA must lead to continuous product and process improvement with verified effectiveness.
4. **FDA Guidance for Industry: Investigating Out-of-Specification (OOS) Test Results for Pharmaceutical Production (2022)**:
   - Prescribes Phase I (Laboratory Investigation) and Phase II (Full-Scale Manufacturing Investigation).

> **Disclaimer**: This application is an educational and technological demonstration prototype. It does NOT claim formal GMP validation, 21 CFR Part 11 electronic signature compliance, or regulatory certification. All test datasets are purely synthetic.

---

### 2. The Core Investigation Lifecycle in API Manufacturing
In API manufacturing, the investigation journey proceeds as follows:
```
[Deviation / OOS Observed] 
       │
       ▼
[Phase I: Laboratory Investigation] 
   - Check instrument calibration, chromatography integration, reagent standards.
       │
       ▼
[Phase II: Manufacturing Root Cause Analysis]
   - Raw material lots, reaction kinetics, temperature excursions, operator actions.
   - Tools: 5 Whys Analysis & Fishbone (Ishikawa) 6M Analysis.
       │
       ▼
[Root Cause Hypotheses Formulation]
   - Categorize by evidence support: Supported vs Unverified vs Contradicted.
       │
       ▼
[CAPA Determination]
   - Corrective (immediate containment & rework) + Preventive (systemic process changes).
   - Effectiveness Verification Criteria.
       │
       ▼
[Quality Assurance (QA) Human Review & Final Disposition]
```

---

### 3. Investigation Methodologies

#### A. The 5 Whys Methodology
- A deductive questioning technique used to explore cause-and-effect relationships underlying a manufacturing anomaly.
- **Rules of Application in Pharma**:
  - Never fabricate intermediate whys if supporting documentation lacks evidence.
  - Distinguish between verified operational facts and unverified operator assumptions.
  - Halt the questioning sequence once a systemic, controllable process or management root cause is reached.

#### B. The Fishbone / Ishikawa (6M) Methodology
Every deviation is analyzed across six universal manufacturing vectors:
1. **Machine (Equipment)**: Reactor agitator RPM, seal integrity, cooling jackets, sensors, calibration drift.
2. **Material (Raw Materials & Solvents)**: Reagent assay, moisture content, supplier changes, lot-to-lot variability.
3. **Method (Process & Procedures)**: Batch manufacturing record instructions, crystallization ramp rate, holding times.
4. **Manpower (Personnel)**: Training records, shift handover gaps, dual-signoff adherence.
5. **Measurement (Analytical Testing)**: HPLC/GC method drift, column degradation, standard purity, sample handling.
6. **Environment (Facilities)**: Cleanroom differential pressure, HVAC temperature/humidity, nitrogen blanketing.

---

### 4. Evidence Traceability & Missing Information Detection
A compliant pharmaceutical investigation relies strictly on traceable physical evidence. 
The AI system enforces:
- **Traceable Facts**: Every finding links to an exact source document, page number, and quote.
- **Missing Information Detection**: Highlighting absent critical data (e.g. "Raw Material RM-4091 Certificate of Analysis moisture value not provided in dossier", "Reactor PT-101 calibration certificate missing").
- **Human In The Loop**: AI findings remain suggestions (`UNVERIFIED`, `EVIDENCE_SUPPORTED`) until formally reviewed, edited, or confirmed by a qualified human quality investigator.
