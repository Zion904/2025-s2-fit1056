import pytest
from app import services

ValidationError = services.ValidationError

def test_create_log_requires_recorded_by_string(tmp_path):
    db = str(tmp_path / "db.json")
    p = services.create_patient(db, "Alice")
    with pytest.raises(ValidationError):
        services.create_log(db, p["id"], recorded_by="")      # empty
    with pytest.raises(ValidationError):
        services.create_log(db, p["id"], recorded_by=None)    # None

def test_create_log_allows_none_mood_and_pain(tmp_path):
    db = str(tmp_path / "db.json")
    p = services.create_patient(db, "Alice")
    # mood=None, pain_level=None should be accepted
    lg = services.create_log(db, p["id"], recorded_by="Nurse", mood=None, pain_level=None)
    assert lg["id"].startswith("log_")

def test_visible_logs_in_range_patient_filter(tmp_path):
    db = str(tmp_path / "db.json")
    a = services.create_patient(db, "Anna")
    b = services.create_patient(db, "Ben")
    d = "2025-10-01"
    services.create_log(db, a["id"], "Nurse", story_notes="A1", log_date=d,
                        consent_obtained=True, visibility_scope="public_demo")
    services.create_log(db, b["id"], "Nurse", story_notes="B1", log_date=d,
                        consent_obtained=True, visibility_scope="public_demo")
    only_a = services.visible_logs_in_range(db, d, d, public_only=True, require_consent=True, patient_id=a["id"])
    assert {x["story_notes"] for x in only_a} == {"A1"}
