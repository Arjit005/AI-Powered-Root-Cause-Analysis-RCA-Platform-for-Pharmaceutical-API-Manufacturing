from backend.app.ai.llm_gateway import LLMGatewayService
from backend.app.core.config import settings

def audit_provider():
    print("=== 1. Probing Models ===")
    models = LLMGatewayService.probe_groq_models()
    print(f"Probed models ({len(models)}): {models}")

    print("\n=== 2. Testing Primary Groq Call (openai/gpt-oss-20b) ===")
    sys_prompt = "You are a JSON generator. Respond strictly with valid JSON: {\"status\": \"ok\", \"model\": \"openai/gpt-oss-20b\"}."
    user_prompt = "Confirm operational status in JSON."
    content, err = LLMGatewayService.call_groq("openai/gpt-oss-20b", sys_prompt, user_prompt)
    print(f"Primary call result:\n  Content: {content}\n  Error: {err}")

    print("\n=== 3. Testing Secondary Groq Call (openai/gpt-oss-120b) ===")
    content2, err2 = LLMGatewayService.call_groq("openai/gpt-oss-120b", sys_prompt, user_prompt)
    print(f"Secondary call result:\n  Content: {content2}\n  Error: {err2}")

    print("\n=== 4. Testing OpenRouter Paid Guardrail ===")
    content_or, err_or = LLMGatewayService.call_openrouter("anthropic/claude-3-opus", sys_prompt, user_prompt)
    print(f"OpenRouter paid guardrail blocked: {err_or}")

    print("\n=== 5. Testing Full RCA Pipeline Live ===")
    output, meta = LLMGatewayService.execute_rca_pipeline(
        "Batch API-X-014 failed QC release for Impurity-D at 0.28% (limit <= 0.15%). Raw material RM-4091 moisture was 0.42%."
    )
    print(f"Pipeline Result:\n  Provider: {meta.get('provider')}\n  Model: {meta.get('model_id')}\n  Fallback Used: {meta.get('fallback_used')}\n  Fallback Reason: {meta.get('fallback_reason')}")
    print(f"  5 Whys Steps: {len(output.five_whys)}\n  Fishbone Factors: {len(output.fishbone.factors)}\n  Hypotheses: {len(output.root_cause_hypotheses)}\n  CAPAs: {len(output.capa_recommendations)}")

if __name__ == "__main__":
    audit_provider()
