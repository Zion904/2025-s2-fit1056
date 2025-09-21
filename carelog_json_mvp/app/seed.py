"""
Seed script to populate a small demo DB.
Usage:
  python -m app.seed /path/to/db.json
"""
import sys
from . import services

def run(db_path: str) -> None:
    alice = services.create_patient(db_path, "Alice Johnson", 72, cultural_notes="Prefers quiet mornings")
    bob = services.create_patient(db_path, "Bob Lee", 55, cultural_notes="Indigenous cultural considerations")
    services.create_log(
        db_path, alice["id"], recorded_by="Nurse Kim",
        mood="neutral", eating="normal", pain_level=3,
        diagnoses=["hypertension"], story_notes="Talked about family visiting next week.",
        consent_obtained=True, visibility_scope="authorised_only"
    )
    services.create_log(
        db_path, bob["id"], recorded_by="Dr Smith",
        mood="anxious", eating="reduced", pain_level=6,
        diagnoses=["type2 diabetes"], story_notes="Worried about work; prefers male doctors.",
        consent_obtained=True, visibility_scope="authorised_only"
    )
    print("Seed complete. Patients:", alice["id"], bob["id"])

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m app.seed /path/to/db.json")
        sys.exit(1)
    run(sys.argv[1])
