# CareLog JSON MVP (Draft-ready)

A minimal JSON-based backend for **CareLog** used in FIT1056 Deliverable 2 (Draft).
It implements core flows so the team can demo and iterate.

## What's included
- `app/models.py` – constants + factory helpers (patient, log)
- `app/repo.py` – JSON persistence with atomic writes
- `app/services.py` – validation + domain rules + visibility filters
- `app/seed.py` – quick seeding for demo data
- `tests/` – pytest: CRUD, validations, visibility, e2e

## Requirements
- Python 3.10+
- (Dev only) `pytest`

```bash
pip install -U pytest
```

## Quick start

### Option A — Run the tiny demo (shows FR1 + FR3)
```bash
python demo.py
```
What it does:
1) Create a fresh `./db.json` (if missing).
2) Create one patient and two logs (one "public_demo", one "authorised_only").
3) Search logs by keyword and by date-range, and print results to console.

### Option B — Seed demo data only
```bash
python -m app.seed ./db.json
```

### Option C — Run tests
```bash
pytest -q
```

## How UI can call the backend (sample)
```python
from app import services
db = "./db.json"

# FR1 (create): patient + daily log
p = services.create_patient(db, "Alice", age=72, cultural_notes="Prefers quiet mornings")
log = services.create_log(db, p["id"], recorded_by="Nurse Kim",
                          mood="neutral", pain_level=3, diagnoses=["hypertension"],
                          story_notes="Talked about family visiting next week.")

# FR3 (search): keyword + optional patient filter
hits = services.search(db, "family", patient_id=p["id"])

# Date-range (YYYY-MM-DD)
res = services.logs_in_range(db, log["log_date"], log["log_date"])
```

## Demo script steps (for marker)
- Create patient → create two logs → search by keyword → show "no results" vs "has results" cases → date-range filter.
This corresponds to the sequence diagram for FR3 (Search Logs).

## Privacy & Consent (minimum viable)
- Each log has `consent_obtained` and `visibility_scope`.
- Use `visible_logs_for_patient` / `visible_logs_in_range` to enforce public/authorised views in UI.

## Limitations (fine for Draft)
- File-based JSON; no concurrency control; adequate for prototype & evaluation.
- Basic validations only (mood list, pain range, ISO dates).

## Packaging for submission
- **PDF report**: D1 updates + Class diagram + 1x Sequence diagram per member + Usability evaluation.
- **ZIP code**: this folder + `README.md` + (optional) `requirements.txt`; tests included.
- Demo: either run `demo.py` or `python -m app.seed ./db.json` then interact via your UI.