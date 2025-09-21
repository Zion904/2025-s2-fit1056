"""
Domain services wrapping the JSON repo with validation and simple rules.
"""

from typing import Optional, List
from datetime import datetime
from . import repo, models

class ValidationError(ValueError):
    pass

def _validate_mood(mood: Optional[str]) -> None:
    if mood is None:
        return
    if mood not in models.ALLOWED_MOODS:
        raise ValidationError(f"mood must be one of {models.ALLOWED_MOODS}")

def _validate_pain(pain_level: Optional[int]) -> None:
    if pain_level is None:
        return
    if not isinstance(pain_level, int):
        raise ValidationError("pain_level must be an integer")
    if pain_level < models.PAIN_MIN or pain_level > models.PAIN_MAX:
        raise ValidationError(f"pain_level must be between {models.PAIN_MIN} and {models.PAIN_MAX}")

def create_patient(db_path: str, name: str, age: int = None, cultural_notes: str = "") -> dict:
    if not name or not isinstance(name, str):
        raise ValidationError("name is required and must be a string")
    patient = models.new_patient(name=name, age=age, cultural_notes=cultural_notes)
    return repo.add_patient(db_path, patient)

def create_log(db_path: str,
               patient_id: str,
               recorded_by: str,
               mood: Optional[str] = None,
               eating: Optional[str] = None,
               pain_level: Optional[int] = None,
               diagnoses: Optional[List[str]] = None,
               story_notes: str = "",
               consent_obtained: bool = True,
               visibility_scope: str = "authorised_only",
               log_date: Optional[str] = None) -> dict:
    if repo.get_patient(db_path, patient_id) is None:
        raise ValidationError("patient_id does not exist")
    if not recorded_by or not isinstance(recorded_by, str):
        raise ValidationError("recorded_by is required and must be a string")
    _validate_mood(mood)
    _validate_pain(pain_level)

    log = models.new_log(
        patient_id=patient_id,
        recorded_by=recorded_by,
        mood=mood,
        eating=eating,
        pain_level=pain_level,
        diagnoses=diagnoses or [],
        story_notes=story_notes,
        consent_obtained=consent_obtained,
        visibility_scope=visibility_scope,
        log_date=log_date,
    )
    return repo.add_log(db_path, log)

def logs_for_patient(db_path: str, patient_id: str) -> list:
    return repo.list_logs_for_patient(db_path, patient_id)

def search(db_path: str, keyword: str, patient_id: str = None) -> list:
    return repo.search_logs(db_path, keyword, patient_id=patient_id)

def logs_in_range(db_path: str, start_date: str, end_date: str) -> list:
    # basic YYYY-MM-DD format check
    for s in (start_date, end_date):
        try:
            datetime.strptime(s, "%Y-%m-%d")
        except Exception as e:
            raise ValidationError("dates must be in YYYY-MM-DD format") from e
    if start_date > end_date:
        raise ValidationError("start_date must be <= end_date")
    return repo.list_logs_by_date_range(db_path, start_date, end_date)


def _filter_visibility(logs: list, public_only: bool = False, require_consent: bool = True) -> list:
    """
    Filter logs by consent and visibility scope.
    - require_consent=True: hide logs where consent_obtained is False
    - public_only=True: keep only logs with visibility_scope == 'public_demo'
      (authorised view should pass public_only=False to see all consented logs)
    """
    result = []
    for lg in logs:
        if require_consent and not bool(lg.get("consent_obtained", False)):
            continue
        if public_only and (lg.get("visibility_scope") != "public_demo"):
            continue
        result.append(lg)
    return result

def visible_logs_for_patient(db_path: str, patient_id: str,
                             public_only: bool = False,
                             require_consent: bool = True) -> list:
    """repo -> filter -> return"""
    logs = repo.list_logs_for_patient(db_path, patient_id)
    return _filter_visibility(logs, public_only=public_only, require_consent=require_consent)

def visible_logs_in_range(db_path: str, start_date: str, end_date: str,
                          public_only: bool = False,
                          require_consent: bool = True,
                          patient_id: str | None = None) -> list:
    """
    Date range + optional patient filter + visibility.
    Reuses logs_in_range() for date validation.
    """
    logs = logs_in_range(db_path, start_date, end_date)  # will validate dates
    if patient_id is not None:
        logs = [lg for lg in logs if lg.get("patient_id") == patient_id]
    return _filter_visibility(logs, public_only=public_only, require_consent=require_consent)
