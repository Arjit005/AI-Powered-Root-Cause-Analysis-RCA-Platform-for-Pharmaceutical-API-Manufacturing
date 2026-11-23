"""
Synthetic Pharmaceutical Dossier Generator.
Generates multi-page realistic searchable PDFs for API-X-014 and REACT-2026-089.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import os

def create_synthetic_pdf_apix(filepath: str):
    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('TitleStyle', parent=styles['Heading1'], fontSize=16, leading=20, textColor=colors.HexColor('#0c4a6e'))
    sub_style = ParagraphStyle('SubStyle', parent=styles['Heading2'], fontSize=12, leading=16, textColor=colors.HexColor('#0369a1'))
    body_style = ParagraphStyle('BodyStyle', parent=styles['Normal'], fontSize=9, leading=13)
    header_style = ParagraphStyle('HeaderStyle', parent=styles['Normal'], fontSize=8, textColor=colors.HexColor('#64748b'))

    story = []

    # --- PAGE 1: Quality Control Analytical Report ---
    story.append(Paragraph("SYNTHETIC DATA FOR DEMONSTRATION PURPOSES ONLY — NOT REAL PHARMACEUTICAL DATA", header_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("APEX PHARMA ACTIVE INGREDIENTS LTD.", title_style))
    story.append(Paragraph("QUALITY CONTROL ANALYTICAL CERTIFICATE & OUT-OF-SPECIFICATION NOTIFICATION", sub_style))
    story.append(Spacer(1, 10))

    meta_table_data = [
        ["Product Name:", "Fictional API-X (Active Substance)", "Investigation ID:", "OOS-2026-014"],
        ["Batch Number:", "API-X-014", "Date of Testing:", "18-Oct-2026"],
        ["Manufacturing Stage:", "Step 4: Final Reaction & Crystallization", "Testing Laboratory:", "QC Analytical Lab 3"]
    ]
    t1 = Table(meta_table_data, colWidths=[120, 150, 120, 140])
    t1.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#1e293b')),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8fafc')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1'))
    ]))
    story.append(t1)
    story.append(Spacer(1, 15))

    story.append(Paragraph("Analytical Findings & Observed Deviation:", sub_style))
    finding_text = (
        "During final release testing by High Performance Liquid Chromatography (HPLC method SOP-QC-702), "
        "Batch API-X-014 exhibited an Out-of-Specification (OOS) chromatographic peak corresponding to Impurity-D. "
        "The measured Impurity-D level was <b>0.28% w/w</b>, which directly breaches the acceptance limit of <b><= 0.15% w/w</b>. "
        "Overall chromatographic purity was determined to be 98.8% (specification >= 99.5%). All other release parameters, "
        "including appearance, residual solvents, and heavy metals, were within nominal specifications."
    )
    story.append(Paragraph(finding_text, body_style))
    story.append(Spacer(1, 10))

    qc_table = [
        ["Test Parameter", "Analytical Method", "Specification Limit", "Measured Result", "Disposition"],
        ["Assay (HPLC)", "SOP-QC-701", "98.5% - 101.5% w/w", "99.1% w/w", "CONFORMS"],
        ["Impurity-D", "SOP-QC-702", "<= 0.15% w/w", "0.28% w/w", "OUT OF SPECIFICATION"],
        ["Single Max Unknown", "SOP-QC-702", "<= 0.10% w/w", "0.06% w/w", "CONFORMS"],
        ["Total Impurities", "SOP-QC-702", "<= 0.50% w/w", "0.64% w/w", "OUT OF SPECIFICATION"],
        ["Karl Fischer Water", "SOP-QC-304", "<= 0.50% w/w", "0.22% w/w", "CONFORMS"]
    ]
    t2 = Table(qc_table, colWidths=[110, 85, 115, 110, 110])
    t2.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e0effe')),
        ('TEXTCOLOR', (3,2), (4,2), colors.HexColor('#991b1b')),
        ('FONTNAME', (3,2), (4,2), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1'))
    ]))
    story.append(t2)
    story.append(Spacer(1, 15))
    story.append(Paragraph("Immediate Phase I Lab Action: Batch placed on strict physical and electronic quarantine. Instrument calibration, column lot, and chromatographic integrations were audited and found compliant.", body_style))

    # --- PAGE 2: Raw Material Testing & Dispensing Slip ---
    story.append(PageBreak())
    story.append(Paragraph("SYNTHETIC DATA FOR DEMONSTRATION PURPOSES ONLY — NOT REAL PHARMACEUTICAL DATA", header_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("MATERIALS MANAGEMENT & DISPENSING AUDIT TRAIL", title_style))
    story.append(Spacer(1, 10))

    rm_text = (
        "Investigation into raw material lots charged during Step 4 synthesis revealed Reagent Lot RM-4091 "
        "(Anhydrous Acetonitrile) was charged in reaction vessel R-202. "
        "Post-incident QC re-analysis of the remaining drums of Lot RM-4091 revealed a Karl Fischer moisture level "
        "of <b>0.42% w/w</b>, drastically exceeding the raw material specification limit of <b><= 0.05% w/w</b>. "
        "Dispensing records indicate this solvent was released from warehouse quarantine under provisional status "
        "before laboratory moisture testing had been formally closed in LIMS."
    )
    story.append(Paragraph(rm_text, body_style))
    story.append(Spacer(1, 10))

    rm_table = [
        ["Material Description", "Lot Number", "Manufacturer / Supplier", "COA Moisture", "Verification Status"],
        ["Anhydrous Acetonitrile", "RM-4091", "SolvChem Global Logistics", "0.42% w/w (Spec <= 0.05%)", "FAIL - MOISTURE HIGH"],
        ["Stage 3 Intermediate", "INT-9822", "Apex Internal Synthesis Plant", "99.1% Purity", "CONFORMS"],
        ["Hydrochloric Acid 37%", "RM-2018", "PureLab Chemical Corp", "37.2% Assay", "CONFORMS"]
    ]
    t3 = Table(rm_table, colWidths=[120, 75, 130, 115, 90])
    t3.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f1f5f9')),
        ('TEXTCOLOR', (3,1), (4,1), colors.HexColor('#b91c1c')),
        ('FONTNAME', (3,1), (4,1), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1'))
    ]))
    story.append(t3)

    # --- PAGE 3: DCS SCADA Thermal Excursion Log ---
    story.append(PageBreak())
    story.append(Paragraph("SYNTHETIC DATA FOR DEMONSTRATION PURPOSES ONLY — NOT REAL PHARMACEUTICAL DATA", header_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("MANUFACTURING PROCESS & DCS SCADA TEMPERATURE AUDIT", title_style))
    story.append(Spacer(1, 10))

    dcs_text = (
        "Batch manufacturing record (BMR) Section 7 specifies that after reagent addition in Reactor R-202, "
        "the reaction slurry must be cooled from 65°C to 18°C at a rate of 1.0°C/minute to initiate controlled crystallization. "
        "SCADA DCS trend logs show that pneumatic jacket cooling valve CV-12 experienced mechanical hesitation, "
        "sticking partially open and delaying the cooling ramp by <b>45 minutes</b> at 65°C. "
        "Chemical literature confirms that intermediate hydrolysis yielding Impurity-D is accelerated at temperatures > 60°C "
        "in the presence of water."
    )
    story.append(Paragraph(dcs_text, body_style))
    story.append(Spacer(1, 15))

    dcs_table = [
        ["Timestamp", "Vessel", "Parameter", "Target Setpoint", "Actual Reading", "Status"],
        ["14-Oct-2026 14:00", "Reactor R-202", "Jacket Temp", "18.0°C", "65.2°C", "DELAYED"],
        ["14-Oct-2026 14:15", "Reactor R-202", "Valve CV-12", "100% Open", "32% Hesitation", "ALARM"],
        ["14-Oct-2026 14:45", "Reactor R-202", "Slurry Temp", "18.0°C", "64.8°C", "EXTENDED DWELL"],
        ["14-Oct-2026 15:30", "Reactor R-202", "Slurry Temp", "18.0°C", "18.4°C", "COOLED"]
    ]
    t4 = Table(dcs_table, colWidths=[90, 80, 80, 85, 95, 100])
    t4.setStyle(TableStyle([
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#fef3c7')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1'))
    ]))
    story.append(t4)

    # --- PAGE 4: Operator Shift Handover & Observations ---
    story.append(PageBreak())
    story.append(Paragraph("SYNTHETIC DATA FOR DEMONSTRATION PURPOSES ONLY — NOT REAL PHARMACEUTICAL DATA", header_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("OPERATOR SHIFT HANDOVER LOG & ANCILLARY OBSERVATIONS", title_style))
    story.append(Spacer(1, 10))

    shift_text = (
        "Shift Handover Log B-Shift (Operator J. Martinez to Lead Operator S. Thomas):\n\n"
        "- Cleanroom humidity during dispensing was recorded at 68% RH due to scheduled HVAC damper servicing.\n"
        "- Nitrogen purge header line valve NV-04 was noted in cracked bypass position during drum hookup.\n"
        "- Valve CV-12 on Reactor R-202 was reported as sluggish during the previous week's CIP cycle but work order was marked low priority.\n"
        "- All operators were certified on SOP-MFG-401 (API-X Crystallization Procedure)."
    )
    story.append(Paragraph(shift_text.replace('\n', '<br/>'), body_style))

    doc.build(story)
    print(f"Created synthetic PDF dossier: {filepath}")

if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    target = os.path.join(out_dir, "API-X-014_OOS_Investigation_Dossier.pdf")
    create_synthetic_pdf_apix(target)
