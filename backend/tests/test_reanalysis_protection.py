"""
Verification of Safe Re-analysis, User-Edit Protection, and Immutable Versions.
"""
from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)

def test_reanalysis_preserves_user_edits():
    print("=== Step 1: Create Investigation & Ingest Dossier ===")
    r_create = client.post("/api/investigations", data={
        "title": "Re-analysis Audit Investigation",
        "batch_number": "API-X-014",
        "api_name": "API-X"
    })
    assert r_create.status_code == 200
    inv_id = r_create.json()["id"]

    # Ingest text
    dossier = "Batch API-X-014 failed QC release for Impurity-D (0.28%). Reagent RM-4091 moisture was 0.42%."
    r_doc = client.post(f"/api/investigations/{inv_id}/documents", data={"raw_text": dossier, "source_type": "text"})
    assert r_doc.status_code == 200

    # Trigger Initial Analysis
    print("=== Step 2: Trigger Initial Analysis ===")
    r_run1 = client.post(f"/api/investigations/{inv_id}/analysis-runs")
    assert r_run1.status_code == 200
    run1_id = r_run1.json()["run_id"]

    # Step 3: User Edits a field
    print("=== Step 3: User Edits Field 'incident.incident_description' ===")
    user_edited_value = "CRITICAL HUMAN AUDIT EDIT: Batch was re-assayed and operator verified drum seal."
    r_edit = client.patch(f"/api/investigations/{inv_id}", json={
        "incident.incident_description": user_edited_value
    })
    assert r_edit.status_code == 200
    current_data = r_edit.json()["current_data"]
    prov = current_data["field_provenances"]["incident.incident_description"]
    assert prov["is_user_modified"] is True
    assert prov["provenance"] == "USER_EDITED"
    assert current_data["incident"]["incident_description"] == user_edited_value
    print(f"User edit confirmed in DB: {prov}")

    # Step 4: Trigger Re-Analysis
    print("=== Step 4: Trigger Re-Analysis ===")
    r_run2 = client.post(f"/api/investigations/{inv_id}/analysis-runs")
    assert r_run2.status_code == 200
    run2_id = r_run2.json()["run_id"]
    assert run1_id != run2_id, "Re-analysis must have a distinct immutable run_id"

    # Step 5: Verify User-Edited Field Was NOT Overwritten
    print("=== Step 5: Verify User Edit Was NOT Overwritten ===")
    r_get = client.get(f"/api/investigations/{inv_id}")
    assert r_get.status_code == 200
    post_reanalysis_data = r_get.json()["investigation"]["current_data"]
    reanalysis_desc = post_reanalysis_data["incident"]["incident_description"]
    reanalysis_prov = post_reanalysis_data["field_provenances"]["incident.incident_description"]

    assert reanalysis_desc == user_edited_value, f"Expected user edit '{user_edited_value}', but was overwritten by '{reanalysis_desc}'"
    assert reanalysis_prov["is_user_modified"] is True
    assert reanalysis_prov["provenance"] == "USER_EDITED"
    print("SUCCESS: User-edited field was completely preserved through re-analysis!")

    # Step 6: Verify Distinct Analysis Runs in Database
    print("=== Step 6: Verify Immutable Run History ===")
    r_status1 = client.get(f"/api/investigations/{inv_id}/analysis-runs/{run1_id}")
    r_status2 = client.get(f"/api/investigations/{inv_id}/analysis-runs/{run2_id}")
    assert r_status1.status_code == 200
    assert r_status2.status_code == 200
    print(f"Run 1 ID: {run1_id} (Status: {r_status1.json()['status']})")
    print(f"Run 2 ID: {run2_id} (Status: {r_status2.json()['status']})")
    print("ALL RE-ANALYSIS & USER-EDIT PROTECTION CRITERIA VERIFIED!")

if __name__ == "__main__":
    test_reanalysis_preserves_user_edits()
