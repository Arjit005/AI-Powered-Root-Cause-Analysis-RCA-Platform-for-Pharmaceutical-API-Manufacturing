"""
Deterministic Precomputed Fixtures for Offline Demonstration Mode.
Fictional Pharmaceutical API Scenario: API-X-014 Out-of-Specification Impurity.
"""
from backend.app.schemas.canonical import (
    StructuredInvestigationOutput,
    ProductBatchInfo,
    IncidentDetails,
    ProcessInformation,
    ContainmentActions,
    EvidenceItem,
    MissingInformationItem,
    FiveWhysStep,
    FishboneFactor,
    FishboneAnalysis,
    FishboneCategory,
    RootCauseHypothesis,
    CAPAAction,
    FieldProvenance,
    ProvenanceType,
    ExtractionStatus,
    EvidenceStatus,
    VerificationStatus,
    HumanReviewStatus,
    CAPAType
)
import uuid

def get_precomputed_apix_investigation(doc_id: str = "doc-apix-014") -> StructuredInvestigationOutput:
    """Returns the authoritative precomputed investigation for Fictional Batch API-X-014."""
    
    ev_1 = EvidenceItem(
        evidence_id="ev-014-01",
        document_id=doc_id,
        filename="API-X-014_Investigation_Dossier.pdf",
        page_number=1,
        supporting_text="Batch API-X-014 exhibited Impurity-D at 0.28% w/w by HPLC assay, exceeding release specification limit of <= 0.15% w/w.",
        source_location="QC Analytical Certificate Section 4.2",
        evidence_type=EvidenceStatus.CONFIRMED_FACT
    )
    ev_2 = EvidenceItem(
        evidence_id="ev-014-02",
        document_id=doc_id,
        filename="API-X-014_Investigation_Dossier.pdf",
        page_number=3,
        supporting_text="Reagent Lot RM-4091 (Anhydrous Acetonitrile) showed Karl Fischer moisture of 0.42% w/w prior to charging, while incoming raw material specification is <= 0.05% w/w.",
        source_location="Warehouse Dispensing Slip & Raw Material Testing Log",
        evidence_type=EvidenceStatus.CONFIRMED_FACT
    )
    ev_3 = EvidenceItem(
        evidence_id="ev-014-03",
        document_id=doc_id,
        filename="API-X-014_Investigation_Dossier.pdf",
        page_number=5,
        supporting_text="Secondary crystallization reactor R-202 jacket cooling valve CV-12 experienced pneumatic seal hesitation during cooling ramp, extending holding time by 45 minutes at 65°C.",
        source_location="SCADA DCS Temperature Log Run Sheet 14",
        evidence_type=EvidenceStatus.CONFIRMED_FACT
    )
    ev_4 = EvidenceItem(
        evidence_id="ev-014-04",
        document_id=doc_id,
        filename="API-X-014_Investigation_Dossier.pdf",
        page_number=7,
        supporting_text="Operator handover sheet notes nitrogen purge header line valve NV-04 was left in cracked bypass during solvent transfer drum hookup.",
        source_location="Shift Handover Log B-Shift",
        evidence_type=EvidenceStatus.INTERPRETATION
    )

    five_whys = [
        FiveWhysStep(
            step_id="why-01",
            sequence_number=1,
            question="Why did final API-X-014 drug substance fail QC release testing?",
            proposed_answer="Analytical HPLC showed Impurity-D level at 0.28%, exceeding the acceptance specification (limit <= 0.15%).",
            supporting_evidence_ids=["ev-014-01"],
            reasoning="Direct analytical confirmation from Quality Control Certificate of Analysis.",
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FiveWhysStep(
            step_id="why-02",
            sequence_number=2,
            question="Why did Impurity-D form in excess during the final crystallization step?",
            proposed_answer="Impurity-D is a hydrolytic degradation byproduct formed when active intermediate reacts with excess aqueous moisture at elevated holding temperatures.",
            supporting_evidence_ids=["ev-014-01", "ev-014-02"],
            reasoning="Chemical mechanism literature indicates hydrolytic ring opening occurs in presence of water.",
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FiveWhysStep(
            step_id="why-03",
            sequence_number=3,
            question="Why was excess moisture present in the reaction vessel R-202?",
            proposed_answer="Solvent reagent lot RM-4091 had elevated Karl Fischer moisture (0.42% vs <= 0.05% spec) and atmospheric humidity entered during drum dispensing.",
            supporting_evidence_ids=["ev-014-02", "ev-014-04"],
            reasoning="Dispensing logs and raw material CoA corroborate moisture ingress.",
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FiveWhysStep(
            step_id="why-04",
            sequence_number=4,
            question="Why was high-moisture solvent lot RM-4091 dispensed without pre-charge verification?",
            proposed_answer="Warehouse automated sampling protocol allowed dispensing under provisional quarantine release before final Karl Fischer lab verification was approved in LIMS.",
            supporting_evidence_ids=["ev-014-02"],
            reasoning="Procedural SOP-WH-302 allowed bypass flag on fast-track API production schedules.",
            verification_status=VerificationStatus.PARTIALLY_SUPPORTED
        ),
        FiveWhysStep(
            step_id="why-05",
            sequence_number=5,
            question="Why did procedural controls fail to block unverified raw material charging?",
            proposed_answer="Lack of electronic hard interlock between LIMS analytical release status and the warehouse dispensing MES scanner terminal.",
            supporting_evidence_ids=["ev-014-02"],
            reasoning="Systemic gap in digital manufacturing execution boundary controls.",
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        )
    ]

    fishbone_factors = [
        FishboneFactor(
            factor_id="fb-m1",
            category=FishboneCategory.MACHINE,
            description="Reactor R-202 cooling control valve CV-12 pneumatic valve sluggish response causing 45 min thermal dwell at 65°C.",
            supporting_evidence_ids=["ev-014-03"],
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FishboneFactor(
            factor_id="fb-mat1",
            category=FishboneCategory.MATERIAL,
            description="Solvent Lot RM-4091 water content 0.42% w/w (Specification <= 0.05% w/w).",
            supporting_evidence_ids=["ev-014-02"],
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FishboneFactor(
            factor_id="fb-meth1",
            category=FishboneCategory.METHOD,
            description="SOP-WH-302 allows provisional dispensing override prior to full laboratory moisture sign-off.",
            supporting_evidence_ids=["ev-014-02"],
            verification_status=VerificationStatus.PARTIALLY_SUPPORTED
        ),
        FishboneFactor(
            factor_id="fb-man1",
            category=FishboneCategory.MANPOWER,
            description="Operator shift transition occurred during nitrogen blanketing check without documented checklist verification.",
            supporting_evidence_ids=["ev-014-04"],
            verification_status=VerificationStatus.UNVERIFIED
        ),
        FishboneFactor(
            factor_id="fb-meas1",
            category=FishboneCategory.MEASUREMENT,
            description="HPLC analytical method suitability and column plate counts were fully compliant (system suitability verified).",
            supporting_evidence_ids=["ev-014-01"],
            verification_status=VerificationStatus.EVIDENCE_SUPPORTED
        ),
        FishboneFactor(
            factor_id="fb-env1",
            category=FishboneCategory.ENVIRONMENT,
            description="Dispensing cleanroom ambient relative humidity was 68% (higher than typical seasonal average of 45%).",
            supporting_evidence_ids=[],
            verification_status=VerificationStatus.UNVERIFIED
        )
    ]

    hypotheses = [
        RootCauseHypothesis(
            hypothesis_id="hyp-014-01",
            description="Out-of-specification Impurity-D resulted from hydrolytic side-reaction catalyzed by elevated moisture in solvent Lot RM-4091 combined with extended thermal holding in Reactor R-202.",
            contributing_factors=[
                "Raw material Lot RM-4091 exceeded Karl Fischer moisture limit (0.42% vs 0.05%).",
                "Sluggish cooling valve CV-12 prolonged batch temperature at 65°C for an extra 45 minutes.",
                "Lack of automated MES hard interlock preventing unapproved raw material dispensing."
            ],
            supporting_evidence_ids=["ev-014-01", "ev-014-02", "ev-014-03"],
            contradicting_evidence_ids=[],
            evidence_gaps=[
                "Raw material supplier Drum Seal Integrity inspection report not attached.",
                "Reactor R-202 preventive maintenance records for valve CV-12 over last 6 months."
            ],
            reasoning="Chemical hydrolysis of the API-X intermediate is thermodynamically favored in high moisture at temperatures > 60°C. Both analytical data and DCS logs directly align with this failure mechanism.",
            evidence_assessment=VerificationStatus.EVIDENCE_SUPPORTED,
            human_review_status=HumanReviewStatus.PENDING_REVIEW
        ),
        RootCauseHypothesis(
            hypothesis_id="hyp-014-02",
            description="Alternative: Analytical chromatography integration artifact or HPLC column degradation simulating high Impurity-D.",
            contributing_factors=["Potential baseline noise or co-eluting excipient peak."],
            supporting_evidence_ids=[],
            contradicting_evidence_ids=["ev-014-01"],
            evidence_gaps=["Re-injection chromatograms using duplicate column not included."],
            reasoning="Phase I lab investigation confirmed column resolution and system suitability met all criteria (Rs > 2.0). Analytical error is ruled unlikely.",
            evidence_assessment=VerificationStatus.CONTRADICTED,
            human_review_status=HumanReviewStatus.PENDING_REVIEW
        )
    ]

    missing_info = [
        MissingInformationItem(
            item_id="miss-01",
            item_name="Supplier Certificate of Analysis (CoA) for Lot RM-4091",
            category="Raw Material Testing",
            why_needed="To verify whether the solvent arrived with high moisture from vendor or absorbed moisture during warehouse storage.",
            criticality="High",
            confirmed_missing=True
        ),
        MissingInformationItem(
            item_id="miss-02",
            item_name="Reactor R-202 Pneumatic Valve CV-12 Preventive Maintenance & Calibration Log",
            category="Equipment History",
            why_needed="To determine if valve sticking is an isolated pneumatic glitch or recurring mechanical failure.",
            criticality="Medium",
            confirmed_missing=True
        ),
        MissingInformationItem(
            item_id="miss-03",
            item_name="Cleanroom HVAC Environmental Log (Humidity & Temp) on Dispensing Date",
            category="Environmental Monitoring",
            why_needed="To establish if open-drum exposure in high humidity contributed to solvent water absorption.",
            criticality="Low",
            confirmed_missing=False
        )
    ]

    capas = [
        CAPAAction(
            capa_id="capa-014-01",
            action_type=CAPAType.CORRECTIVE,
            action_description="Quarantine remaining drums of Solvent Lot RM-4091 across all warehouses and conduct 100% moisture re-testing.",
            related_hypothesis_id="hyp-014-01",
            justification="Immediate containment to ensure no other production batches use compromised solvent.",
            expected_outcome="Prevention of further batch contamination across concurrent synthesis runs.",
            suggested_effectiveness_check="Verification of quarantine status in ERP/LIMS and zero usage in subsequent batches.",
            review_status=HumanReviewStatus.PENDING_REVIEW
        ),
        CAPAAction(
            capa_id="capa-014-02",
            action_type=CAPAType.CORRECTIVE,
            action_description="Perform mechanical overhaul, actuator seal replacement, and stroke-calibration on Reactor R-202 valve CV-12.",
            related_hypothesis_id="hyp-014-01",
            justification="Resolves the 45-minute thermal delay anomaly in crystallization cooling loop.",
            expected_outcome="Valve responds within calibrated specification (< 5 seconds stroke time).",
            suggested_effectiveness_check="3-point stroke testing and calibration documentation sign-off by Plant Engineering.",
            review_status=HumanReviewStatus.PENDING_REVIEW
        ),
        CAPAAction(
            capa_id="capa-014-03",
            action_type=CAPAType.PREVENTIVE,
            action_description="Implement hard electronic interlock between LIMS moisture testing release and MES barcode dispensing scanner (disable manual supervisor override SOP-WH-302).",
            related_hypothesis_id="hyp-014-01",
            justification="Eliminates the systemic failure mode permitting charging of unreleased raw materials.",
            expected_outcome="Zero raw materials can be scanned or dispensed without completed 'PASSED' QC status.",
            suggested_effectiveness_check="Review 100 consecutive dispensing transactions after 60 days to verify zero bypass instances.",
            review_status=HumanReviewStatus.PENDING_REVIEW
        ),
        CAPAAction(
            capa_id="capa-014-04",
            action_type=CAPAType.PREVENTIVE,
            action_description="Revise Step 4 BMR cooling monitoring procedure to mandate QA notification if crystallization ramp exceeds 15 minutes variance.",
            related_hypothesis_id="hyp-014-01",
            justification="Provides early operational escalation before thermal degradation thresholds are breached.",
            expected_outcome="Immediate operator containment if reactor cooling rates deviate.",
            suggested_effectiveness_check="Audit of the next 5 API-X batch records for completed temperature variance verification signatures.",
            review_status=HumanReviewStatus.PENDING_REVIEW
        )
    ]

    field_provenances = {
        "product_batch.api_name": FieldProvenance(
            field_path="product_batch.api_name",
            original_ai_value="Fictional API-X (Synthetic Intermediate)",
            current_user_value="Fictional API-X (Synthetic Intermediate)",
            provenance=ProvenanceType.AI_EXTRACTED,
            extraction_status=ExtractionStatus.EXTRACTED,
            evidence_ids=["ev-014-01"]
        ),
        "product_batch.batch_number": FieldProvenance(
            field_path="product_batch.batch_number",
            original_ai_value="API-X-014",
            current_user_value="API-X-014",
            provenance=ProvenanceType.AI_EXTRACTED,
            extraction_status=ExtractionStatus.EXTRACTED,
            evidence_ids=["ev-014-01"]
        ),
        "incident.incident_description": FieldProvenance(
            field_path="incident.incident_description",
            original_ai_value="Final release testing of Batch API-X-014 failed due to Out-of-Specification Impurity-D at 0.28% w/w (limit <= 0.15% w/w).",
            current_user_value="Final release testing of Batch API-X-014 failed due to Out-of-Specification Impurity-D at 0.28% w/w (limit <= 0.15% w/w).",
            provenance=ProvenanceType.AI_EXTRACTED,
            extraction_status=ExtractionStatus.EXTRACTED,
            evidence_ids=["ev-014-01"]
        )
    }

    return StructuredInvestigationOutput(
        schema_version="1.0.0",
        investigation_title="OOS Impurity-D Investigation — Batch API-X-014",
        product_batch=ProductBatchInfo(api_name="Fictional API-X (Synthetic Intermediate)", batch_number="API-X-014"),
        incident=IncidentDetails(
            incident_date="2026-10-18",
            manufacturing_stage="Step 4: Final Reaction & Crystallization",
            incident_description="Final release testing of Batch API-X-014 failed due to Out-of-Specification Impurity-D at 0.28% w/w (limit <= 0.15% w/w).",
            expected_result="Impurity-D <= 0.15% w/w; Chromatographic purity >= 99.5%",
            observed_result="Impurity-D = 0.28% w/w; Total purity = 98.8%",
            incident_category="Out of Specification (OOS) - Chemical Impurity"
        ),
        process=ProcessInformation(
            equipment_ids=["R-202 (Crystallizer)", "CV-12 (Cooling Valve)", "HPLC-04 (Waters Alliance)"],
            raw_materials=[
                {"name": "Anhydrous Acetonitrile", "lot": "RM-4091", "parameter": "Moisture: 0.42% (OOS)"},
                {"name": "API-X Stage 3 Intermediate", "lot": "INT-9822", "parameter": "Purity: 99.1%"}
            ],
            process_parameters={
                "Crystallization Temperature Target": "15°C to 20°C",
                "Observed Thermal Hold": "65°C for 45 min",
                "Solvent Moisture Spec": "<= 0.05% w/w"
            },
            manufacturing_observations="Cooling ramp delayed due to sluggish pneumatic valve CV-12 actuation."
        ),
        containment=ContainmentActions(
            immediate_actions=[
                "Batch API-X-014 placed on immediate Physical and Electronic Quality Quarantine.",
                "Warehouse dispensing for Solvent Lot RM-4091 locked in ERP system.",
                "Phase I Laboratory Investigation completed; analytical testing procedure verified error-free."
            ]
        ),
        evidence=[ev_1, ev_2, ev_3, ev_4],
        missing_information=missing_info,
        five_whys=five_whys,
        fishbone=FishboneAnalysis(factors=fishbone_factors),
        root_cause_hypotheses=hypotheses,
        capa_recommendations=capas,
        field_provenances=field_provenances
    )
