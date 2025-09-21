# CareLog JSON MVP (No SQL)

A minimal, beginner-friendly JSON storage backend for **CareLog**.
- No SQL/SQLite required — everything is saved in a single `db.json` file.
- Provides CRUD for patients and daily logs, keyword search, and date-range queries.
- Includes pytest tests.

## Structure
```
app/
  __init__.py
  models.py      # constants + dict factories
  repo.py        # JSON persistence (atomic writes)
  services.py    # validation + high-level ops for UI
tests/
  test_repo.py   # pytest: basic happy path
```

## Quick start
1) Create a venv (optional) and install pytest if you want to run tests:
```
pip install pytest
```

2) Run tests:
```
pytest -q
```

3) Seed demo data (creates `db.json` if missing):
```
python -m app.seed ./db.json
```

4) How UI can use this (pseudo-code):
```python
from app import services

db_path = "./db.json"
p = services.create_patient(db_path, name="Alice", age=72, cultural_notes="Prefers quiet mornings")
log = services.create_log(db_path, patient_id=p["id"], recorded_by="Nurse Kim",
                          mood="neutral", pain_level=3, diagnoses=["hypertension"],
                          story_notes="Talked about family visiting next week.")
```

## Notes for team-mates
- **B (UI/UX)**: You can call `services.create_patient`, `services.create_log`, `services.logs_for_patient`,
  `services.search`, and `services.logs_in_range` directly from Streamlit.
- **A (Architect)**: Align class diagram entities with fields used here. You can extend `models.py` safely.
- **D (QA)**: Expand `tests/` to cover negative and boundary cases (invalid mood, pain out of range, etc.).

## Privacy & Consent (minimum)
- Each log has `consent_obtained` and `visibility_scope` fields. Enforce visibility in UI and tests.
- Follow your report's ethics & privacy section to document boundaries and data minimisation.

## Limitations
- File-based JSON is simple but not suited for multi-user concurrency/heavy writes.
- This is fine for an MVP/prototype as required by the assignment.
