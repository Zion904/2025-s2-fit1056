import os, json, tempfile
from app import repo, models, services

def test_patient_crud_and_logs():
    with tempfile.TemporaryDirectory() as tmp:
        db = os.path.join(tmp, "db.json")

        # create two patients
        p1 = services.create_patient(db, "Alice", 70, "Prefers quiet mornings")
        p2 = services.create_patient(db, "Bob", 55, "Indigenous cultural considerations")
        assert p1["id"].startswith("pt_")
        assert p2["id"].startswith("pt_")

        # add logs
        l1 = services.create_log(db, p1["id"], recorded_by="Nurse A", mood="happy", pain_level=2,
                                 diagnoses=["flu"], story_notes="Told a funny story.")
        l2 = services.create_log(db, p1["id"], recorded_by="Nurse B", mood="sad", pain_level=7,
                                 diagnoses=["flu"], story_notes="Misses family.")
        l3 = services.create_log(db, p2["id"], recorded_by="Nurse A", mood="neutral", pain_level=4,
                                 diagnoses=["diabetes"], story_notes="Prefers quiet mornings.")

        # list logs per patient
        logs_p1 = services.logs_for_patient(db, p1["id"])
        assert len(logs_p1) == 2
        logs_p2 = services.logs_for_patient(db, p2["id"])
        assert len(logs_p2) == 1

        # search keyword
        s1 = services.search(db, "funny", patient_id=p1["id"])
        assert len(s1) == 1

        # date range
        # All logs are "today", so range covering today should include all 3
        today = l1["log_date"]
        r = services.logs_in_range(db, today, today)
        assert len(r) == 3
