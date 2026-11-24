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
    def call_groq(cls, model_id: str, system_prompt: str, user_prompt: str) -> Tuple[Optional[str], Optional[str]]:
        """Invokes Groq with bounded timeout and JSON mode."""
        if not settings.GROQ_API_KEY:
            return None, "GROQ_API_KEY not configured"

        from groq import Groq
        client = Groq(api_key=settings.GROQ_API_KEY)

        try:
            response = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.1,
                timeout=settings.LLM_TIMEOUT_SECONDS
            )
            content = response.choices[0].message.content
            return content, None
        except Exception as e:
            err_msg = str(e)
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
                        timeout=settings.LLM_TIMEOUT_SECONDS
                    )
                    return retry_resp.choices[0].message.content, None
                except Exception as retry_err:
                    err_msg = f"Groq 429 persisted after backoff: {retry_err}"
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
    def normalize_json_payload(cls, raw_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Normalizes potential camelCase or alternative JSON structures into canonical schema."""
        normalized = dict(raw_dict)

        # Title mapping
        if "investigation_title" not in normalized:
            if "title" in normalized:
                normalized["investigation_title"] = normalized.pop("title")
            elif "incidentDetails" in normalized and "title" in normalized["incidentDetails"]:
                normalized["investigation_title"] = normalized["incidentDetails"]["title"]
            elif "incident" in normalized and "incident_description" in normalized["incident"]:
                normalized["investigation_title"] = f"Investigation: {normalized['incident']['incident_description'][:50]}..."
            else:
                normalized["investigation_title"] = "Root Cause Analysis Investigation"

        # Incident mapping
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

        # Five Whys mapping
        if "five_whys" not in normalized and "fiveWhys" in normalized:
            whys = normalized.pop("fiveWhys")
            normalized["five_whys"] = []
            for i, w in enumerate(whys):
                normalized["five_whys"].append({
                    "step_id": f"why-{i+1}",
                    "sequence_number": i + 1,
                    "question": w.get("why") or w.get("question", f"Why level {i+1}?"),
                    "proposed_answer": w.get("answer") or w.get("proposed_answer", "Observed variation."),
                    "supporting_evidence_ids": w.get("supporting_evidence_ids", []),
                    "verification_status": "EVIDENCE_SUPPORTED"
                })

        # Fishbone mapping
        cat_map = {
            "materials": "Material",
            "material": "Material",
            "machines": "Machine",
            "machine": "Machine",
            "methods": "Method",
            "method": "Method",
            "measurements": "Measurement",
            "measurement": "Measurement",
            "manpower": "Manpower",
            "environment": "Environment",
            "personnel": "Manpower",
            "people": "Manpower"
        }

        if "fishbone" in normalized and isinstance(normalized["fishbone"], dict):
            if "factors" in normalized["fishbone"] and isinstance(normalized["fishbone"]["factors"], list):
                for f in normalized["fishbone"]["factors"]:
                    raw_cat = str(f.get("category", "")).lower().strip()
                    f["category"] = cat_map.get(raw_cat, "Material")
            else:
                factors = []
                for cat, val in normalized["fishbone"].items():
                    desc = val if isinstance(val, str) else val.get("issue") or str(val)
                    factors.append({
                        "factor_id": f"fb-{cat[:3].lower()}",
                        "category": cat_map.get(cat.lower().strip(), "Material"),
                        "description": desc,
                        "verification_status": "EVIDENCE_SUPPORTED"
                    })
                normalized["fishbone"] = {"factors": factors}

        # CAPA recommendations mapping
        if "capa_recommendations" not in normalized and "capaRecommendations" in normalized:
            capas_raw = normalized.pop("capaRecommendations")
            capas = []
            if isinstance(capas_raw, dict):
                for act in capas_raw.get("correctiveActions", []):
                    desc = act if isinstance(act, str) else act.get("action", "")
                    eff = act.get("effectivenessVerification", "") if isinstance(act, dict) else ""
                    capas.append({
                        "capa_id": f"capa-c-{len(capas)+1}",
                        "action_type": "CORRECTIVE",
                        "action_description": desc,
                        "justification": "Immediate remediation",
                        "expected_outcome": "Resolution of defect",
                        "suggested_effectiveness_check": eff or "Verification test",
                        "review_status": "PENDING_REVIEW"
                    })
                for act in capas_raw.get("preventiveActions", []):
                    desc = act if isinstance(act, str) else act.get("action", "")
                    eff = act.get("effectivenessVerification", "") if isinstance(act, dict) else ""
                    capas.append({
                        "capa_id": f"capa-p-{len(capas)+1}",
                        "action_type": "PREVENTIVE",
                        "action_description": desc,
                        "justification": "Recurrence prevention",
                        "expected_outcome": "Systemic containment",
                        "suggested_effectiveness_check": eff or "SOP audit check",
                        "review_status": "PENDING_REVIEW"
                    })
            normalized["capa_recommendations"] = capas

        # Evidence provenance mapping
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

        # 5. Safety Net: Synthetic Pharmaceutical Intelligence Engine Fallback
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
