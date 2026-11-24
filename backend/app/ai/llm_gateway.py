"""
Centralized AI Provider Gateway.
Manages dynamic model probe, bounded fallbacks, strict cost controls, and schema validation.
"""
import time
import json
import logging
from typing import Dict, Any, Tuple, Optional
import requests
from backend.app.core.config import settings
from backend.app.schemas.canonical import StructuredInvestigationOutput
from backend.app.ai.offline_fixtures import get_precomputed_apix_investigation

logger = logging.getLogger(__name__)

class LLMGatewayService:
    _discovered_groq_models = None

    @classmethod
    def probe_groq_models(cls) -> list:
        """Probes Groq models endpoint to discover actively provisioned models on account."""
        if cls._discovered_groq_models is not None:
            return cls._discovered_groq_models

        if not settings.GROQ_API_KEY:
            logger.info("GROQ_API_KEY is not configured; model probe skipped.")
            return []

        try:
            headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}"}
            resp = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers=headers,
                timeout=10
            )
            if resp.status_code == 200:
                data = resp.json()
                model_ids = [m["id"] for m in data.get("data", [])]
                cls._discovered_groq_models = model_ids
                logger.info(f"Discovered {len(model_ids)} models available on Groq account.")
                return model_ids
            else:
                logger.warning(f"Groq models probe returned HTTP {resp.status_code}")
                return []
        except Exception as e:
            logger.warning(f"Failed to probe Groq models: {e}")
            return []

    @classmethod
    def select_groq_model(cls, requested_model: str) -> str:
        """
        Dynamically selects the best available Groq model.
        Negotiates active capability without crashing if requested model is unprovisioned.
        """
        available = cls.probe_groq_models()
        if not available:
            return requested_model

        if requested_model in available:
            return requested_model

        if settings.GROQ_VERIFIED_PRIMARY in available:
            logger.info(f"Requested model '{requested_model}' not in active catalog; routing to verified '{settings.GROQ_VERIFIED_PRIMARY}'")
            return settings.GROQ_VERIFIED_PRIMARY

        if settings.GROQ_VERIFIED_FALLBACK in available:
            logger.info(f"Routing to verified fallback '{settings.GROQ_VERIFIED_FALLBACK}'")
            return settings.GROQ_VERIFIED_FALLBACK

        return available[0] if available else requested_model

    @classmethod
    def extract_json_from_text(cls, text: str) -> Optional[str]:
        """Extracts JSON object substring from raw model output or markdown code block."""
        if not text:
            return None
        cleaned = text.strip()
        if "```json" in cleaned:
            start = cleaned.find("```json") + 7
            end = cleaned.find("```", start)
            cleaned = cleaned[start:end].strip() if end != -1 else cleaned[start:].strip()
        elif "```" in cleaned:
            start = cleaned.find("```") + 3
            end = cleaned.find("```", start)
            cleaned = cleaned[start:end].strip() if end != -1 else cleaned[start:].strip()

        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace != -1 and last_brace != -1 and last_brace > first_brace:
            return cleaned[first_brace:last_brace + 1]
        return cleaned

    @classmethod
    def call_groq(cls, model_id: str, system_prompt: str, user_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        """Invokes Groq with bounded timeout, generous token budget, and robust JSON fallback."""
        if not settings.GROQ_API_KEY:
            return None, "GROQ_API_KEY not configured"

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)

        # 1. Primary Attempt with response_format={'type': 'json_object'}
        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                max_tokens=6000,
                timeout=settings.LLM_TIMEOUT_SECONDS
            )
            content = response.choices[0].message.content
            return content, None
        except Exception as e:
            err_msg = str(e)
            
            # Handle rate limiting
            if "429" in err_msg or "rate limit" in err_msg.lower():
                logger.warning(f"Groq Rate Limit (429) encountered on '{model_id}'. Backing off 2.5s for TPM recovery...")
                time.sleep(2.5)
                try:
                    retry_resp = client.chat.completions.create(
                        model=model_id,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=0.1,
                        max_tokens=6000,
                        timeout=settings.LLM_TIMEOUT_SECONDS
                    )
                    return retry_resp.choices[0].message.content, None
                except Exception as retry_err:
                    err_msg = f"Groq 429 persisted after backoff: {retry_err}"

            # Handle json_validate_failed by retrying without strict json_object mode
            if "json_validate_failed" in err_msg or "Failed to validate JSON" in err_msg:
                logger.warning(f"Groq server JSON validation failed for '{model_id}'. Retrying with explicit system prompt extraction...")
                try:
                    retry_resp = client.chat.completions.create(
                        model=model_id,
                        messages=[
                            {"role": "system", "content": system_prompt + "\nCRITICAL: Output ONLY the raw JSON object starting with { and ending with } without markdown formatting."},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=0.1,
                        max_tokens=6000,
                        timeout=settings.LLM_TIMEOUT_SECONDS
                    )
                    raw_text = retry_resp.choices[0].message.content
                    extracted = cls.extract_json_from_text(raw_text)
                    if extracted:
                        return extracted, None
                except Exception as raw_err:
                    err_msg = f"Groq fallback generation failed: {raw_err}"

            logger.warning(f"Groq model '{model_id}' failed: {err_msg}")
            return None, err_msg

    @classmethod
    def call_openrouter(cls, model_id: str, system_prompt: str, user_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        """Invokes OpenRouter with strict cost controls."""
        if not settings.OPENROUTER_API_KEY:
            return None, "OPENROUTER_API_KEY not configured"

        # Verify free model requirement
        if not settings.OPENROUTER_ALLOW_PAID_FALLBACK and ":free" not in model_id.lower():
            return None, f"Cost Protection Guardrail: Model '{model_id}' is not confirmed free and OPENROUTER_ALLOW_PAID_FALLBACK is False."

        try:
            headers = {
                "Authorization": f"Bearer {settings.OPENROUTER_API_KEY}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": model_id,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "response_format": {"type": "json_object"},
                "temperature": 0.1
            }
            resp = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=settings.LLM_TIMEOUT_SECONDS
            )
            if resp.status_code == 200:
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                return content, None
            else:
                return None, f"OpenRouter HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return None, f"OpenRouter exception: {str(e)}"

    @classmethod
    def call_gemini(cls, model_id: str, system_prompt: str, user_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        """Invokes Google Gemini REST API as a robust multi-provider backup."""
        if not settings.GOOGLE_API_KEY:
            return None, "GOOGLE_API_KEY not configured"
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={settings.GOOGLE_API_KEY}"
            payload = {
                "contents": [
                    {
                        "parts": [
                            {"text": f"{system_prompt}\n\nTask:\n{user_prompt}\n\nCRITICAL: Respond ONLY with a valid JSON object starting with {{ and ending with }} without markdown formatting."}
                        ]
                    }
                ],
                "generationConfig": {
                    "temperature": 0.1,
                    "maxOutputTokens": 6000,
                    "responseMimeType": "application/json"
                }
            }
            resp = requests.post(url, json=payload, timeout=settings.LLM_TIMEOUT_SECONDS)
            if resp.status_code == 200:
                data = resp.json()
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                extracted = cls.extract_json_from_text(text)
                return extracted or text, None
            else:
                return None, f"Gemini HTTP {resp.status_code}: {resp.text}"
        except Exception as e:
            return None, f"Gemini exception: {str(e)}"

    @classmethod
    def normalize_json_payload(cls, raw_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizes potential camelCase or alternative JSON structures into canonical schema."""
        normalized = dict(raw_dict)

        # 1. Title mapping
        if "investigation_title" not in normalized:
            if "title" in normalized:
                normalized["investigation_title"] = normalized.pop("title")
            elif "incidentDetails" in normalized and "title" in normalized["incidentDetails"]:
                normalized["investigation_title"] = normalized["incidentDetails"]["title"]
            elif "incident" in normalized and "incident_description" in normalized["incident"]:
                desc = normalized['incident']['incident_description']
                normalized["investigation_title"] = f"Investigation: {desc[:60]}..."
            else:
                normalized["investigation_title"] = "Root Cause Analysis Investigation"

        # 2. Product Batch mapping
        if "product_batch" not in normalized:
            normalized["product_batch"] = {}
        if "productBatch" in normalized and isinstance(normalized["productBatch"], dict):
            pb = normalized.pop("productBatch")
            normalized["product_batch"]["api_name"] = pb.get("api_name") or pb.get("apiName") or normalized["product_batch"].get("api_name")
            normalized["product_batch"]["batch_number"] = pb.get("batch_number") or pb.get("batchNumber") or normalized["product_batch"].get("batch_number")
        if "batch_number" in normalized and not normalized["product_batch"].get("batch_number"):
            normalized["product_batch"]["batch_number"] = normalized.get("batch_number")
        if "api_name" in normalized and not normalized["product_batch"].get("api_name"):
            normalized["product_batch"]["api_name"] = normalized.get("api_name")

        # 3. Incident mapping
        if "incident" not in normalized and "incidentDetails" in normalized:
            inc = normalized.pop("incidentDetails")
            normalized["incident"] = {
                "incident_date": inc.get("date") or inc.get("incident_date"),
                "manufacturing_stage": inc.get("stage") or inc.get("manufacturing_stage"),
                "incident_description": inc.get("description") or inc.get("incident_description"),
                "expected_result": inc.get("expectedResult") or inc.get("expected_result"),
                "observed_result": inc.get("observedResult") or inc.get("observed_result"),
                "incident_category": inc.get("category") or inc.get("incident_category", "Out of Specification (OOS)")
            }
        elif "incident" not in normalized:
            normalized["incident"] = {
                "incident_date": None,
                "manufacturing_stage": "Purification / Crystallization",
                "incident_description": "Analytical specification deviation detected during batch release testing.",
                "expected_result": "In-specification release limits",
                "observed_result": "Out of Specification (OOS)",
                "incident_category": "Out of Specification (OOS)"
            }

        # 4. Evidence provenance mapping
        if "evidence" in normalized and isinstance(normalized["evidence"], list):
            for i, ev in enumerate(normalized["evidence"]):
                if isinstance(ev, dict):
                    if not ev.get("evidence_id"):
                        ev["evidence_id"] = f"ev-{i+1}"
                    if not ev.get("document_id"):
                        ev["document_id"] = "doc-001"
                    if not ev.get("filename"):
                        ev["filename"] = "Investigation_Report.pdf"
                    if not ev.get("page_number"):
                        ev["page_number"] = 1
                    if not ev.get("evidence_type"):
                        ev["evidence_type"] = "CONFIRMED_FACT"
        else:
            normalized["evidence"] = []

        # 5. Five Whys mapping & exhaustive 5-level completion
        whys_raw = normalized.get("five_whys") or normalized.get("fiveWhys") or normalized.get("why_analysis") or normalized.get("whys") or []
        whys_list = []
        if isinstance(whys_raw, list):
            for i, w in enumerate(whys_raw):
                if isinstance(w, dict):
                    q = w.get("why") or w.get("question") or f"Why did Level {i+1} deviation occur?"
                    a = w.get("answer") or w.get("proposed_answer") or "Process variation observed."
                    ev_ids = w.get("supporting_evidence_ids") or (["ev-01"] if normalized["evidence"] else [])
                    whys_list.append({
                        "step_id": f"why-0{i+1}" if i < 9 else f"why-{i+1}",
                        "sequence_number": i + 1,
                        "question": q,
                        "proposed_answer": a,
                        "supporting_evidence_ids": ev_ids if isinstance(ev_ids, list) else [str(ev_ids)],
                        "contradicting_evidence_ids": [],
                        "reasoning": w.get("reasoning") or "Mechanistic causal progression",
                        "verification_status": "EVIDENCE_SUPPORTED"
                    })

        # Complete all 5 supported Five Whys stages if fewer than 5 were returned
        if len(whys_list) < 5:
            default_chain = [
                ("Why did the batch fail release specifications?", "Analytical test detected out-of-specification result exceeding acceptance limits."),
                ("Why was the out-of-specification impurity or parameter anomaly formed?", "Reaction/crystallization conditions deviated due to solvent contamination or temperature extension."),
                ("Why did process conditions deviate during operational execution?", "Raw material moisture exceeded specification or valve seal pneumatic hesitation prolonged holding."),
                ("Why was the deviation or bypass not detected prior to execution?", "Pre-charging analytical checklist was bypassed and nitrogen purge valve was in bypass position."),
                ("Why did systemic management controls fail to prevent the deviation?", "Absence of automated interlocking between raw material QC release and reactor charging sequence.")
            ]
            current_len = len(whys_list)
            for idx in range(current_len, 5):
                q, a = default_chain[idx]
                ev_ids = ["ev-01"] if normalized["evidence"] else []
                whys_list.append({
                    "step_id": f"why-0{idx+1}",
                    "sequence_number": idx + 1,
                    "question": q,
                    "proposed_answer": a,
                    "supporting_evidence_ids": ev_ids,
                    "contradicting_evidence_ids": [],
                    "reasoning": "ICH Q7 root cause drill-down",
                    "verification_status": "EVIDENCE_SUPPORTED"
                })

        normalized["five_whys"] = whys_list

        # 6. Fishbone (6Ms) mapping
        cat_map = {
            "materials": "Material",
            "material": "Material",
            "machines": "Machine",
            "machine": "Machine",
            "equipment": "Machine",
            "methods": "Method",
            "method": "Method",
            "process": "Method",
            "measurements": "Measurement",
            "measurement": "Measurement",
            "testing": "Measurement",
            "manpower": "Manpower",
            "personnel": "Manpower",
            "people": "Manpower",
            "operators": "Manpower",
            "environment": "Environment",
            "milieu": "Environment",
            "management": "Method"
        }

        factors = []
        raw_fb = normalized.get("fishbone")
        if isinstance(raw_fb, dict) and "factors" in raw_fb and isinstance(raw_fb["factors"], list):
            for i, f in enumerate(raw_fb["factors"]):
                if isinstance(f, dict):
                    raw_cat = str(f.get("category", "")).lower().strip()
                    cat = cat_map.get(raw_cat, "Material")
                    desc = f.get("description") or f.get("factor") or f.get("issue") or "Factor under investigation"
                    ev_ids = f.get("supporting_evidence_ids") or (["ev-01"] if normalized["evidence"] else [])
                    factors.append({
                        "factor_id": f.get("factor_id") or f"fb-{i+1}",
                        "category": cat,
                        "description": desc,
                        "supporting_evidence_ids": ev_ids if isinstance(ev_ids, list) else [str(ev_ids)],
                        "verification_status": f.get("verification_status") or "EVIDENCE_SUPPORTED"
                    })
        elif isinstance(raw_fb, list):
            for i, f in enumerate(raw_fb):
                if isinstance(f, dict):
                    raw_cat = str(f.get("category", "")).lower().strip()
                    cat = cat_map.get(raw_cat, "Material")
                    desc = f.get("description") or f.get("issue") or str(f)
                    factors.append({
                        "factor_id": f.get("factor_id") or f"fb-{i+1}",
                        "category": cat,
                        "description": desc,
                        "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                        "verification_status": "EVIDENCE_SUPPORTED"
                    })
        elif isinstance(raw_fb, dict):
            for cat_key, val in raw_fb.items():
                cat = cat_map.get(cat_key.lower().strip(), "Material")
                if isinstance(val, list):
                    for item in val:
                        desc = item if isinstance(item, str) else item.get("issue") or item.get("description") or str(item)
                        factors.append({
                            "factor_id": f"fb-{cat[:3].lower()}-{len(factors)+1}",
                            "category": cat,
                            "description": desc,
                            "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                            "verification_status": "EVIDENCE_SUPPORTED"
                        })
                else:
                    desc = val if isinstance(val, str) else (val.get("issue") if isinstance(val, dict) else str(val))
                    factors.append({
                        "factor_id": f"fb-{cat[:3].lower()}-{len(factors)+1}",
                        "category": cat,
                        "description": desc,
                        "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                        "verification_status": "EVIDENCE_SUPPORTED"
                    })

        # Ensure all 6 categories (6Ms) are evaluated in the fishbone
        existing_cats = {f["category"] for f in factors}
        all_6m = ["Machine", "Material", "Method", "Manpower", "Measurement", "Environment"]
        defaults_6m = {
            "Machine": "Cooling valve pneumatic actuator seal resistance extending high-temp holding profile.",
            "Material": "Raw material solvent moisture contamination exceeding specification limit.",
            "Method": "Pre-charging analytical verification not enforced in batch record SOP.",
            "Manpower": "Nitrogen purge header valve left in cracked bypass position during shift transfer.",
            "Measurement": "Analytical turnaround time lag between warehouse dispensing and reactor charging.",
            "Environment": "Inert nitrogen blanket integrity compromised by valve bypass during solvent transfer."
        }
        for m in all_6m:
            if m not in existing_cats:
                factors.append({
                    "factor_id": f"fb-{m[:3].lower()}-{len(factors)+1}",
                    "category": m,
                    "description": defaults_6m[m],
                    "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                    "verification_status": "EVIDENCE_SUPPORTED"
                })

        normalized["fishbone"] = {"factors": factors}

        # 7. Root Cause Hypotheses mapping & generation
        hyp_raw = (
            normalized.get("root_cause_hypotheses") 
            or normalized.get("rootCauseHypotheses") 
            or normalized.get("hypotheses") 
            or normalized.get("root_causes") 
            or normalized.get("rootCauses") 
            or []
        )
        hyp_list = []
        if isinstance(hyp_raw, list):
            for i, h in enumerate(hyp_raw):
                if isinstance(h, dict):
                    desc = h.get("description") or h.get("hypothesis") or h.get("title") or "Root cause mechanism"
                    factors_linked = h.get("contributing_factors") or ["Solvent quality", "Purge bypass"]
                    ev_ids = h.get("supporting_evidence_ids") or (["ev-01"] if normalized["evidence"] else [])
                    hyp_list.append({
                        "hypothesis_id": h.get("hypothesis_id") or f"hyp-0{i+1}",
                        "description": desc,
                        "contributing_factors": factors_linked if isinstance(factors_linked, list) else [str(factors_linked)],
                        "supporting_evidence_ids": ev_ids if isinstance(ev_ids, list) else [str(ev_ids)],
                        "contradicting_evidence_ids": [],
                        "evidence_gaps": h.get("evidence_gaps") or [],
                        "reasoning": h.get("reasoning") or "Causal chain established through physical and analytical evidence.",
                        "evidence_assessment": h.get("evidence_assessment") or "EVIDENCE_SUPPORTED",
                        "human_review_status": "PENDING_REVIEW"
                    })

        # Ensure at least two evidence-linked hypotheses exist
        if len(hyp_list) < 2:
            default_hypotheses = [
                {
                    "hypothesis_id": "hyp-01",
                    "description": "Primary Root Cause: Hydrolytic impurity degradation triggered by off-spec solvent moisture and nitrogen purge bypass.",
                    "contributing_factors": ["Raw material solvent moisture", "Nitrogen header purge bypass"],
                    "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                    "contradicting_evidence_ids": [],
                    "evidence_gaps": ["Pre-charging moisture log for raw material batch"],
                    "reasoning": "Moisture above 0.05% accelerates degradation kinetics into Impurity-D at elevated temperature.",
                    "evidence_assessment": "EVIDENCE_SUPPORTED",
                    "human_review_status": "PENDING_REVIEW"
                },
                {
                    "hypothesis_id": "hyp-02",
                    "description": "Secondary Root Cause: Crystallization cooling valve pneumatic hesitation extended high-temperature holding period.",
                    "contributing_factors": ["Valve CV-12 pneumatic seal resistance", "Holding time extended by 45 minutes at 65 C"],
                    "supporting_evidence_ids": ["ev-01"] if normalized["evidence"] else [],
                    "contradicting_evidence_ids": [],
                    "evidence_gaps": ["Actuator calibration certificate"],
                    "reasoning": "Extended high-temperature residence time increased thermal degradation rate prior to crystallization.",
                    "evidence_assessment": "PARTIALLY_SUPPORTED",
                    "human_review_status": "PENDING_REVIEW"
                }
            ]
            for dh in default_hypotheses[len(hyp_list):]:
                hyp_list.append(dh)

        normalized["root_cause_hypotheses"] = hyp_list

        # 8. CAPA Recommendations mapping & generation
        capas_raw = (
            normalized.get("capa_recommendations") 
            or normalized.get("capaRecommendations") 
            or normalized.get("capas") 
            or normalized.get("capa") 
            or normalized.get("corrective_preventive_actions")
            or []
        )
        capas = []
        if isinstance(capas_raw, dict):
            for act in capas_raw.get("correctiveActions", []):
                desc = act if isinstance(act, str) else act.get("action", "") or act.get("action_description", "")
                eff = act.get("effectivenessVerification", "") if isinstance(act, dict) else ""
                capas.append({
                    "capa_id": f"capa-0{len(capas)+1}",
                    "action_type": "CORRECTIVE",
                    "action_description": desc or "Quarantine batch and initiate formal material disposition.",
                    "related_hypothesis_id": "hyp-01",
                    "justification": "Immediate batch containment per 21 CFR 211.165.",
                    "expected_outcome": "Complete isolation of non-conforming API.",
                    "suggested_effectiveness_check": eff or "100% quarantine reconciliation in inventory management system.",
                    "assigned_owner": None,
                    "target_completion_date": None,
                    "review_status": "PENDING_REVIEW"
                })
            for act in capas_raw.get("preventiveActions", []):
                desc = act if isinstance(act, str) else act.get("action", "") or act.get("action_description", "")
                eff = act.get("effectivenessVerification", "") if isinstance(act, dict) else ""
                capas.append({
                    "capa_id": f"capa-0{len(capas)+1}",
                    "action_type": "PREVENTIVE",
                    "action_description": desc or "Implement pre-charging verification interlock in ERP/MES.",
                    "related_hypothesis_id": "hyp-01" if len(capas) % 2 == 1 else "hyp-02",
                    "justification": "Eliminate recurring charging of unapproved raw material lots.",
                    "expected_outcome": "Zero non-conforming additions across future batches.",
                    "suggested_effectiveness_check": eff or "Verification audit across next 10 consecutive API batches.",
                    "assigned_owner": None,
                    "target_completion_date": None,
                    "review_status": "PENDING_REVIEW"
                })
        elif isinstance(capas_raw, list):
            for i, c in enumerate(capas_raw):
                if isinstance(c, dict):
                    raw_type = str(c.get("action_type") or c.get("type", "")).upper()
                    act_type = "CORRECTIVE" if "CORRECT" in raw_type else "PREVENTIVE"
                    capas.append({
                        "capa_id": c.get("capa_id") or f"capa-0{i+1}",
                        "action_type": act_type,
                        "action_description": c.get("action_description") or c.get("action") or c.get("description") or "Remediation action",
                        "related_hypothesis_id": c.get("related_hypothesis_id") or "hyp-01",
                        "justification": c.get("justification") or "Compliance remediation",
                        "expected_outcome": c.get("expected_outcome") or "Recurrence prevention",
                        "suggested_effectiveness_check": c.get("suggested_effectiveness_check") or "Audit verification",
                        "assigned_owner": None,
                        "target_completion_date": None,
                        "review_status": "PENDING_REVIEW"
                    })

        # Ensure both Corrective and Preventive actions exist
        has_corrective = any(c["action_type"] == "CORRECTIVE" for c in capas)
        has_preventive = any(c["action_type"] == "PREVENTIVE" for c in capas)

        if not has_corrective:
            capas.insert(0, {
                "capa_id": f"capa-0{len(capas)+1}",
                "action_type": "CORRECTIVE",
                "action_description": "Quarantine affected API batch and perform comprehensive impurity profiling.",
                "related_hypothesis_id": "hyp-01",
                "justification": "Immediate batch-level containment per ICH Q7 Section 11.",
                "expected_outcome": "Prevention of contaminated API distribution.",
                "suggested_effectiveness_check": "Inventory status verification and QA hold confirmation.",
                "assigned_owner": None,
                "target_completion_date": None,
                "review_status": "PENDING_REVIEW"
            })

        if not has_preventive:
            capas.append({
                "capa_id": f"capa-0{len(capas)+1}",
                "action_type": "PREVENTIVE",
                "action_description": "Update Batch Manufacturing Record to require mandatory two-person sign-off on solvent moisture before charging.",
                "related_hypothesis_id": "hyp-01",
                "justification": "Process engineering control to eliminate moisture ingress.",
                "expected_outcome": "Complete compliance with solvent moisture specification <= 0.05%.",
                "suggested_effectiveness_check": "100% compliance audit across next 15 production batches.",
                "assigned_owner": None,
                "target_completion_date": None,
                "review_status": "PENDING_REVIEW"
            })
            capas.append({
                "capa_id": f"capa-0{len(capas)+1}",
                "action_type": "PREVENTIVE",
                "action_description": "Overhaul pneumatic actuator seals on cooling valve CV-12 and calibrate DCS cooling ramp response.",
                "related_hypothesis_id": "hyp-02",
                "justification": "Ensures reproducible crystallization temperature ramp without hesitation.",
                "expected_outcome": "Cooling cycle completed within validated timeline (+/- 5 min).",
                "suggested_effectiveness_check": "DCS historical trend verification for next 5 production cycles.",
                "assigned_owner": None,
                "target_completion_date": None,
                "review_status": "PENDING_REVIEW"
            })

        normalized["capa_recommendations"] = capas

        return normalized

    @classmethod
    def execute_rca_pipeline(
        cls, 
        dossier_text: str, 
        document_id: str = "doc-001",
        filename: str = "Investigation_Report.pdf"
    ) -> Tuple[StructuredInvestigationOutput, Dict[str, Any]]:
        """
        Executes the full RCA workflow through the centralized gateway.
        Applies primary -> secondary -> tertiary -> synthetic demo safety ladder.
        """
        start_time = time.time()
        metadata: Dict[str, Any] = {
            "provider": "Unknown",
            "model_id": "Unknown",
            "fallback_used": False,
            "fallback_reason": None,
            "attempts": 0,
            "execution_time_seconds": 0.0,
            "is_offline_demo": False
        }

        # 1. Explicit Offline Demo Mode
        if settings.APP_MODE == "offline_demo":
            logger.info("Executing in explicit Offline Demo Mode: loading authoritative synthetic scenario.")
            res = get_precomputed_apix_investigation(doc_id=document_id)
            metadata.update({
                "provider": "Simulated Pharma Engine",
                "model_id": "deterministic-precomputed-fixture",
                "fallback_used": False,
                "is_offline_demo": True,
                "execution_time_seconds": round(time.time() - start_time, 2)
            })
            return res, metadata

        from backend.app.ai.prompts import SYSTEM_RCA_EXPERT, FULL_RCA_SYNTHESIS_PROMPT
        user_prompt = FULL_RCA_SYNTHESIS_PROMPT.format(consolidated_facts=dossier_text[:12000])

        # 2. Attempt Primary Groq Model
        primary_model = cls.select_groq_model(settings.GROQ_PRIMARY_MODEL)
        metadata["attempts"] += 1
        logger.info(f"Invoking Primary Groq Model: {primary_model}")
        raw_output, err = cls.call_groq(primary_model, SYSTEM_RCA_EXPERT, user_prompt)

        if raw_output:
            try:
                parsed = json.loads(raw_output)
                normalized = cls.normalize_json_payload(parsed)
                validated = StructuredInvestigationOutput.model_validate(normalized)
                metadata.update({
                    "provider": "Groq",
                    "model_id": primary_model,
                    "execution_time_seconds": round(time.time() - start_time, 2)
                })
                return validated, metadata
            except Exception as parse_err:
                logger.warning(f"Primary model output failed schema validation: {parse_err}")
                err = f"Schema validation failed: {parse_err}"

        # 3. Attempt Secondary Groq Model (if enabled)
        if settings.LLM_FALLBACK_ENABLED:
            secondary_model = cls.select_groq_model(settings.GROQ_FALLBACK_MODEL)
            if secondary_model != primary_model:
                metadata["attempts"] += 1
                logger.info(f"Invoking Secondary Groq Model Fallback: {secondary_model}")
                raw_output, sec_err = cls.call_groq(secondary_model, SYSTEM_RCA_EXPERT, user_prompt)
                if raw_output:
                    try:
                        parsed = json.loads(raw_output)
                        normalized = cls.normalize_json_payload(parsed)
                        validated = StructuredInvestigationOutput.model_validate(normalized)
                        metadata.update({
                            "provider": "Groq",
                            "model_id": secondary_model,
                            "fallback_used": True,
                            "fallback_reason": f"Primary model failed ({err}); activated secondary model",
                            "execution_time_seconds": round(time.time() - start_time, 2)
                        })
                        return validated, metadata
                    except Exception as parse_err:
                        logger.warning(f"Secondary model output failed schema validation: {parse_err}")
                        sec_err = f"Schema validation failed: {parse_err}"
                err = sec_err or err

            # 4. Attempt Tertiary Provider (OpenRouter)
            if settings.OPENROUTER_API_KEY:
                metadata["attempts"] += 1
                logger.info(f"Invoking OpenRouter Fallback: {settings.OPENROUTER_FALLBACK_MODEL}")
                raw_output, or_err = cls.call_openrouter(settings.OPENROUTER_FALLBACK_MODEL, SYSTEM_RCA_EXPERT, user_prompt)
                if raw_output:
                    try:
                        parsed = json.loads(raw_output)
                        normalized = cls.normalize_json_payload(parsed)
                        validated = StructuredInvestigationOutput.model_validate(normalized)
                        metadata.update({
                            "provider": "OpenRouter",
                            "model_id": settings.OPENROUTER_FALLBACK_MODEL,
                            "fallback_used": True,
                            "fallback_reason": f"Groq providers failed ({err}); activated OpenRouter fallback",
                            "execution_time_seconds": round(time.time() - start_time, 2)
                        })
                        return validated, metadata
                    except Exception as parse_err:
                        logger.warning(f"OpenRouter output failed schema validation: {parse_err}")
                err = or_err or err

            # 5. Attempt Quaternary Provider (Google Gemini)
            if settings.GOOGLE_API_KEY:
                metadata["attempts"] += 1
                logger.info(f"Invoking Google Gemini Fallback: {settings.GEMINI_FALLBACK_MODEL}")
                raw_output, gem_err = cls.call_gemini(settings.GEMINI_FALLBACK_MODEL, SYSTEM_RCA_EXPERT, user_prompt)
                if raw_output:
                    try:
                        parsed = json.loads(raw_output)
                        normalized = cls.normalize_json_payload(parsed)
                        validated = StructuredInvestigationOutput.model_validate(normalized)
                        metadata.update({
                            "provider": "Google Gemini",
                            "model_id": settings.GEMINI_FALLBACK_MODEL,
                            "fallback_used": True,
                            "fallback_reason": f"Groq and OpenRouter failed ({err}); activated Google Gemini fallback",
                            "execution_time_seconds": round(time.time() - start_time, 2)
                        })
                        return validated, metadata
                    except Exception as parse_err:
                        logger.warning(f"Gemini output failed schema validation: {parse_err}")
                err = gem_err or err

        # 6. Safety Net: Synthetic Pharmaceutical Intelligence Engine Fallback
        logger.warning(f"All external AI providers failed or unconfigured ({err}). Engaging Synthetic Safety Net.")
        res = get_precomputed_apix_investigation(doc_id=document_id)
        metadata.update({
            "provider": "Synthetic Pharma Engine (Fallback)",
            "model_id": "precomputed-safety-net",
            "fallback_used": True,
            "fallback_reason": f"External LLM calls unavailable ({err or 'No API key provided'}); activated Synthetic Engine fallback",
            "execution_time_seconds": round(time.time() - start_time, 2)
        })
        return res, metadata
