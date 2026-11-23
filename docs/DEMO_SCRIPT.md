# PRODUCT DEMONSTRATION SCRIPT (5–8 MINUTES)
## Enterprise AI-Powered RCA Module — Pharmaceutical Manufacturing

This script guides the presenter through the recorded user demonstration video required by the internship evaluation.

---

### [0:00 – 1:00] Introduction & Problem Context
- **Visual**: Show the Investigation Dashboard (`http://localhost:5173`).
- **Talking Points**:
  - *"Welcome. Today I am demonstrating the AI-Powered Root Cause Analysis (RCA) Platform designed specifically for pharmaceutical Active Pharmaceutical Ingredient (API) manufacturers."*
  - *"In pharmaceutical manufacturing under ICH Q7 and ICH Q9(R1), when a batch deviates from specification, quality teams must conduct a rigorous investigation, evaluate physical evidence, deduce the root cause using 5 Whys and Fishbone diagrams, and establish verified CAPA plans."*
  - *"Notice our live system status in the top bar: Connected to Neon PostgreSQL, powered by Groq's open-weight models with bounded fallbacks, and strictly isolated from client-side credential exposure."*

---

### [1:00 – 2:30] Document Ingestion & AI Auto-Population
- **Visual**: Click **"Load Scenario (API-X-014)"** or create a new investigation and upload `synthetic_data/API-X-014_OOS_Investigation_Dossier.pdf`.
- **Talking Points**:
  - *"Let's examine Batch API-X-014. On the left panel, you see our 4-page synthetic investigation dossier containing the QC analytical certificate, raw material logs, DCS temperature history, and operator handover notes."*
  - *"With one click, our LangGraph 10-node orchestrator processes the document. Notice how it automatically populates the central RCA form — extracting the batch number, API name, Out-of-Specification Impurity-D at 0.28%, and containment actions."*
  - *"Crucially, note the field provenance badges: every value is clearly marked as 'AI Extracted' and links to its exact source page."*

---

### [2:30 – 4:00] Deductive 5 Whys & Fishbone (6Ms) Analysis
- **Visual**: Click the **5 Whys Analysis** tab, then the **Fishbone (6Ms)** tab.
- **Talking Points**:
  - *"Under the 5 Whys tab, the AI constructs a grounded, deductive causal chain rather than generic assumptions."*
  - *"Why did the batch fail? Impurity-D exceeded specification. Why did it form? Hydrolysis of the intermediate in the presence of water at high temperatures. Why was water present? Solvent Lot RM-4091 had Karl Fischer moisture at 0.42% versus the 0.05% limit. Why was it charged? Lack of an electronic interlock between LIMS and the warehouse dispensing MES scanner."*
  - *"Clicking any supporting evidence pill on Why Level 3 immediately highlights the raw material testing log on Page 2 in our left-hand dossier viewer."*
  - *"On the Fishbone tab, potential contributing factors are mapped across Machine, Material, Method, Manpower, Measurement, and Environment."*

---

### [4:00 – 5:30] Root Causes & CAPA Recommendations
- **Visual**: Switch to **Root Causes** tab, then **CAPA Recommendations** tab.
- **Talking Points**:
  - *"On the Root Causes tab, notice our regulatory guardrail: The AI assesses the hypothesis as 'Evidence Supported', but the status remains 'Pending Review'. The AI is strictly advisory — only an authorized human investigator can confirm a cause."*
  - *"Let's accept Hypothesis 1 and reject the alternative hypothesis regarding analytical HPLC column artifact, which was contradicted by QC suitability data."*
  - *"Under CAPA Recommendations, we have actionable Corrective Actions (quarantine remaining solvent drums, overhaul valve CV-12) and systemic Preventive Actions (implementing a hard LIMS-MES barcode dispensing interlock). Each action contains explicit suggested effectiveness verification criteria."*

---

### [5:30 – 7:00] Human Review, User-Edit Protection & Formal Sign-Off
- **Visual**: Edit a field in the form (e.g. Incident Description). Click **"Save Draft"**, then click **"QA Disposition"**.
- **Talking Points**:
  - *"Notice that when I edit a field, the provenance badge shifts from 'AI Extracted' to 'User Edited'. If we re-run the AI analysis, our change-management engine guarantees that user modifications are NEVER overwritten."*
  - *"Finally, as Lead Quality Assurance Investigator, I click 'QA Disposition'. I record my name, role, review decision, and justification notes, permanently writing the disposition to the PostgreSQL audit trail."*
  - *"This delivers a closed-loop, compliant, evidence-traced pharmaceutical RCA workflow."*
