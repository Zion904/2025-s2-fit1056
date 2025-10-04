"""
Adapter: Streamlit UI <-> domain services/repo (JSON).
- Uses absolute imports for reliability with Streamlit.
- Normalises field names to tolerate slight backend differences.
"""

from typing import List, Dict, Any, Optional
import os

from carelog_json_mvp.app import services, repo  # absolute import

DB_PATH = os.environ.get("CARELOG_DB_PATH", "carelog_db.json")

# ---------- Helpers ----------
def _pid(p: dict) -> str | None:
    return p.get("patient_id") or p.get("id")

def _normalise_patients(lst: List[dict]) -> List[dict]:
    out = []
    for p in lst:
        out.append({
            "patient_id": _pid(p),
            "name": p.get("name"),
            "gender": p.get("gender"),
            "age": p.get("age"),
            "cultural_notes": p.get("cultural_notes"),
        })
    return out

# ---------- Patients ----------
def list_patients() -> List[Dict[str, Any]]:
    if hasattr(repo, "list_patients"):
        return _normalise_patients(repo.list_patients(DB_PATH))  # type: ignore[attr-defined]
    # Fallback: try reading raw db if available (best-effort)
    if hasattr(repo, "_read_db"):  # type: ignore[attr-defined]
        db = repo._read_db(DB_PATH)  # type: ignore[attr-defined]
        return _normalise_patients(db.get("patients", []))
    return []

def upsert_patient(p: Dict[str, Any]) -> Dict[str, Any]:
    pid = p.get("patient_id")
    name = p.get("name")
    age = p.get("age")
    cultural_notes = p.get("cultural_notes") or ", ".join(p.get("tags", []))
    if pid and hasattr(repo, "update_patient"):
        return repo.update_patient(DB_PATH, pid, {
            "name": name,
            "age": age,
            "cultural_notes": cultural_notes
        })  # type: ignore[attr-defined]
    return services.create_patient(DB_PATH, name=name, age=age, cultural_notes=cultural_notes)

# ---------- Logs ----------
def create_daily_log(payload: Dict[str, Any]) -> Dict[str, Any]:
    # UI uses restricted_visibility toggle; map to visibility_scope
    visibility = "authorised_only" if payload.get("restricted_visibility") else "public_demo"
    return services.create_log(
        db_path=DB_PATH,
        patient_id=payload["patient_id"],
        recorded_by=payload.get("author_role", "Care Staff"),
        mood=payload.get("mood"),
        eating=payload.get("appetite"),
        pain_level=payload.get("pain_level"),
        diagnoses=payload.get("diagnosis_tags", []),
        story_notes=payload.get("story", ""),
        consent_obtained=bool(payload.get("consent_obtained", True)),
        visibility_scope=visibility,
        log_date=payload.get("date"),
    )

def update_daily_log(log_id: str, patch: Dict[str, Any]) -> Dict[str, Any]:
    if hasattr(repo, "update_log"):
        mapped = {
            "mood": patch.get("mood"),
            "eating": patch.get("appetite"),
            "pain_level": patch.get("pain_level"),
            "diagnoses": patch.get("diagnosis_tags"),
            "story_notes": patch.get("story"),
            "consent_obtained": patch.get("consent_obtained"),
            "visibility_scope": "authorised_only" if patch.get("restricted_visibility") else "public_demo",
            "log_date": patch.get("date"),
        }
        return repo.update_log(DB_PATH, log_id, mapped)  # type: ignore[attr-defined]
    raise NotImplementedError("Updating logs is not implemented in repo/services.")

def search_logs(patient_id: Optional[str], date_from: Optional[str], date_to: Optional[str], keyword: str) -> List[Dict[str, Any]]:
    # Prefer consent-aware date range if dates present
    if date_from and date_to:
        logs = services.visible_logs_in_range(
            db_path=DB_PATH,
            start_date=date_from,
            end_date=date_to,
            public_only=False,
            require_consent=True,
            patient_id=patient_id,
        )
        if keyword:
            kw = keyword.lower()
            logs = [lg for lg in logs if kw in ((lg.get("story_notes") or lg.get("story") or "").lower())]
        return logs

    # Keyword-only
    if keyword:
        return services.search(DB_PATH, keyword=keyword, patient_id=patient_id)
    # Patient-only
    if patient_id:
        return services.logs_for_patient(DB_PATH, patient_id)
    return []

def list_logs_by_patient(patient_id: str) -> List[Dict[str, Any]]:
    return services.logs_for_patient(DB_PATH, patient_id)