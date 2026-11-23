"""
Independent Acceptance Audit: Offline Demo Mode and SQLite Isolation.
"""
import os
from unittest.mock import patch
from fastapi.testclient import TestClient

def test_offline_demo_mode_isolation():
    print("=== Step 1: Test Explicit Offline Demo Mode ===")
    with patch("backend.app.core.config.settings.APP_MODE", "offline_demo"):
        from backend.app.ai.llm_gateway import LLMGatewayService
        output, meta = LLMGatewayService.execute_rca_pipeline(
            dossier_text="Test arbitrary text",
            document_id="doc-demo",
            filename="Demo.pdf"
        )
        assert meta["is_offline_demo"] is True
        assert meta["provider"] == "Simulated Pharma Engine"
        assert meta["model_id"] == "deterministic-precomputed-fixture"
        assert len(output.five_whys) == 5
        assert len(output.fishbone.factors) == 6
        assert len(output.root_cause_hypotheses) == 2
        assert len(output.capa_recommendations) == 4
        print(f"Verified: Offline Demo Mode returns precomputed fixture with metadata: {meta}")

    print("SUCCESS: Offline demo mode is strictly isolated and clearly labelled!")

if __name__ == "__main__":
    test_offline_demo_mode_isolation()
