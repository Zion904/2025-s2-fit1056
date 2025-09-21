"""
CareLog models (simple constants + factory helpers).
"""

from datetime import datetime

# Allowed values (you can extend later with team A)
ALLOWED_MOODS = ["happy", "neutral", "sad", "anxious", "angry", "tired"]
PAIN_MIN, PAIN_MAX = 0, 10

def now_iso() -> str:
    """Return current UTC time in ISO 8601 format."""
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"

def new_patient(name: str, age: int = None, cultural_notes: str = "") -> dict:
    """Create a patient dict. 'id' filled by service when saved."""
    return {
        "id": None,  # will be assigned
        "name": name,
        "age": age,
        "cultural_notes": cultural_notes or "",
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }

def new_log(patient_id: str,
            recorded_by: str,
            mood: str = None,
            eating: str = None,
            pain_level: int = None,
            diagnoses: list = None,
            story_notes: str = "",
            consent_obtained: bool = True,
            visibility_scope: str = "authorised_only",
            log_date: str = None) -> dict:
    """
    Create a log dict for a patient.
    mood: one of ALLOWED_MOODS (or None)
    pain_level: integer 0..10 (or None)
    diagnoses: list of strings (or None -> [])
    log_date: ISO 8601 date (YYYY-MM-DD) or None -> today UTC
    """
    if diagnoses is None:
        diagnoses = []
    if log_date is None:
        log_date = datetime.utcnow().date().isoformat()

    return {
        "id": None,  # will be assigned
        "patient_id": patient_id,
        "recorded_by": recorded_by,
        "log_date": log_date,
        "mood": mood,
        "eating": eating,               # e.g., "normal", "reduced", "poor"
        "pain_level": pain_level,       # 0..10
        "diagnoses": diagnoses,         # list[str]
        "story_notes": story_notes,     # unstructured
        "consent_obtained": bool(consent_obtained),
        "visibility_scope": visibility_scope,  # "authorised_only" | "public_demo"
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
