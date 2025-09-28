import os, tempfile, pytest
from app import services

def test_e2e_public_vs_authorised_views():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")
        p = services.create_patient(db, "E2E Alice", 60, "notes")

        # create three logs with different visibility and consent
        services.create_log(
            db, p["id"], recorded_by="Nurse",
            story_notes="public ok", consent_obtained=True,
            visibility_scope="public_demo"
        )
        services.create_log(
            db, p["id"], recorded_by="Nurse",
            story_notes="authorised only", consent_obtained=True,
            visibility_scope="authorised_only"
        )
        services.create_log(
            db, p["id"], recorded_by="Nurse",
            story_notes="no consent", consent_obtained=False,
            visibility_scope="public_demo"
        )

        auth_view = services.visible_logs_for_patient(
            db, p["id"], public_only=False, require_consent=True
        )
        txt = " | ".join(lg["story_notes"] for lg in auth_view)
        assert "public ok" in txt and "authorised only" in txt and "no consent" not in txt

        public_view = services.visible_logs_for_patient(
            db, p["id"], public_only=True, require_consent=True
        )
        txt2 = " | ".join(lg["story_notes"] for lg in public_view)
        assert "public ok" in txt2 and "authorised only" not in txt2 and "no consent" not in txt2
