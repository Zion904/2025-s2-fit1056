import os, tempfile, pytest
from app import services

def test_create_log_patient_must_exist():
    # se a temporary db.json in a temporary directory, so it won’t affect project’s db.json.
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")
        with pytest.raises(services.ValidationError):
            services.create_log(db, "pt_not_exist", recorded_by="Nurse", mood="happy")
        
def test_mood_and_pain_validation():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")
        p = services.create_patient(db, "Alice", 70, "notes")

        # invalid mood
        with pytest.raises(services.ValidationError):
            services.create_log(db, p["id"], recorded_by="Nurse", mood="excited")  

        # invalid pain (must be int, cant be string)
        with pytest.raises(services.ValidationError):
            services.create_log(db, p["id"], recorded_by="Nurse", pain_level="5")

        # invalid pain (out of range)
        with pytest.raises(services.ValidationError):
            services.create_log(db, p["id"], recorded_by="Nurse", pain_level=11)

        # the edge values should include 0 and 10
        services.create_log(db, p["id"], recorded_by="Nurse", pain_level=0)
        services.create_log(db, p["id"], recorded_by="Nurse", pain_level=10)

def test_date_range_validation_and_visible_range():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")
        p = services.create_patient(db, "Bob")

        # the wrong date format 
        with pytest.raises(services.ValidationError):
            services.logs_in_range(db, "2025/09/20", "2025-09-20")

        # the start_date is after end_date
        with pytest.raises(services.ValidationError):
            services.logs_in_range(db, "2025-09-21", "2025-09-20")

        # create a public log and test if it is working
        lg = services.create_log(
            db, p["id"], recorded_by="Nurse",
            story_notes="public ok", consent_obtained=True,
            visibility_scope="public_demo"
        )
        d = lg["log_date"]
        res = services.visible_logs_in_range(db, d, d, public_only=True)
        assert any(x["story_notes"] == "public ok" for x in res)

def test_visibility_filter_public_vs_authorised():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")
        p = services.create_patient(db, "Alice")

        # create three logs with different visibility and consent
        services.create_log(db, p["id"], recorded_by="Nurse",
                            story_notes="public ok", consent_obtained=True,
                            visibility_scope="public_demo")
        services.create_log(db, p["id"], recorded_by="Nurse",
                            story_notes="authorised only", consent_obtained=True,
                            visibility_scope="authorised_only")
        services.create_log(db, p["id"], recorded_by="Nurse",
                            story_notes="no consent", consent_obtained=False,
                            visibility_scope="public_demo")
        
        # can see only consent_obtained true
        auth_view = services.visible_logs_for_patient(db, p["id"], public_only=False, require_consent=True)
        texts = " | ".join(lg["story_notes"] for lg in auth_view)
        assert "public ok" in texts and "authorised only" in texts and "no consent" not in texts

        # can see only public_demo and consent_obtained true
        public_view = services.visible_logs_for_patient(db, p["id"], public_only=True, require_consent=True)
        texts2 = " | ".join(lg["story_notes"] for lg in public_view)
        assert "public ok" in texts2 and "authorised only" not in texts2 and "no consent" not in texts2
        