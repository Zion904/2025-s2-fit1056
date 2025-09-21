"""
JSON Repository: file-based persistence for CareLog.

- One db.json file with top-level keys: {"patients": [], "logs": []}
- All operations read -> modify -> atomic write.
"""

import json, os, uuid, tempfile, shutil
from typing import Tuple, Dict, Any

DEFAULT_DB_CONTENT = {"patients": [], "logs": []}

def ensure_db(db_path: str) -> None:
    """Create a new db file if missing, with default structure."""
    if not os.path.exists(db_path):
        _atomic_write(db_path, DEFAULT_DB_CONTENT)

def _read_db(db_path: str) -> Dict[str, Any]:
    """Read JSON DB into memory. Assumes ensure_db was called."""
    with open(db_path, "r", encoding="utf-8") as f:
        return json.load(f)

def _atomic_write(db_path: str, data: Dict[str, Any]) -> None:
    """Write JSON atomically by using a temp file + replace."""
    dir_ = os.path.dirname(db_path) or "."
    fd, tmp = tempfile.mkstemp(prefix="db_", suffix=".json", dir=dir_)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            # write dict to jason file
            json.dump(data, f, ensure_ascii=False, indent=2)
        # On POSIX, replace is atomic
        shutil.move(tmp, db_path)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)

def _generate_id(prefix: str) -> str:
    """Generate a simple unique id with a prefix."""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"

# -------- Patient CRUD --------

def add_patient(db_path: str, patient: dict) -> dict:
    """Insert a new patient and return it  (with id)."""
    ensure_db(db_path)
    db = _read_db(db_path)
    patient = dict(patient)  # copy can be modified, not the original
    patient["id"] = _generate_id("pt")
    db["patients"].append(patient)
    _atomic_write(db_path, db)
    return patient

def get_patient(db_path: str, patient_id: str) -> dict | None:
    ensure_db(db_path)
    db = _read_db(db_path)
    for p in db["patients"]:
        if p.get("id") == patient_id:
            return p
    return None

def list_patients(db_path: str) -> list:
    ensure_db(db_path)
    db = _read_db(db_path)
    return list(db["patients"])

def update_patient(db_path: str, patient_id: str, updates: dict) -> dict | None:
    """Update an existing patient by id. Return updated dict or None if missing."""
    ensure_db(db_path)
    db = _read_db(db_path)
    updated = None
    for i in range(len(db["patients"])):
        p = db["patients"][i] # one patient
        if p.get("id") == patient_id:
            new_p = dict(p)
            for k, v in updates.items(): # key and value
                if k != "id": # don't allow id change
                    new_p[k] = v
            db["patients"][i] = new_p
            updated = new_p
            break
    if updated is not None:
        _atomic_write(db_path, db)
    return updated

# -------- Logs CRUD & queries --------

def add_log(db_path: str, log: dict) -> dict:
    """Insert a new log and return it (with id)."""
    ensure_db(db_path)
    db = _read_db(db_path)
    log = dict(log)
    log["id"] = _generate_id("log")
    db["logs"].append(log)
    _atomic_write(db_path, db)
    return log

def list_logs_for_patient(db_path: str, patient_id: str) -> list:
    ensure_db(db_path)
    db = _read_db(db_path)
    result = []
    for lg in db["logs"]:
        if lg.get("patient_id") == patient_id:
            result.append(lg)
    return result

def list_logs_by_date_range(db_path: str, start_date: str, end_date: str) -> list:
    """Return logs with start_date <= log_date <= end_date (YYYY-MM-DD)."""
    ensure_db(db_path)
    db = _read_db(db_path)
    result = []
    for lg in db["logs"]:
        d = lg.get("log_date")
        if d is not None and start_date <= d <= end_date:
            result.append(lg)
    return result

def search_logs(db_path: str, keyword: str, patient_id: str | None = None) -> list:
    """Keyword search in story_notes and diagnoses."""
    ensure_db(db_path)
    db = _read_db(db_path)
    kw = (keyword or "").strip().lower()
    result = []
    for lg in db["logs"]:
        if patient_id is not None and lg.get("patient_id") != patient_id:
            continue
        text = (lg.get("story_notes") or "") + " " + " ".join(lg.get("diagnoses") or [])
        if kw in text.lower():
            result.append(lg)
    return result
