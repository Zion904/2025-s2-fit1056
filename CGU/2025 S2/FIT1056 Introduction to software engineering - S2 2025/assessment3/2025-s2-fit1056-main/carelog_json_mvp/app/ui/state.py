from dataclasses import dataclass, field
from typing import Optional, Dict, Any

ROLES = ["Care Staff", "Admin", "Patient"]

@dataclass
class UiState:
    role: str = "Care Staff"
    consent_obtained: bool = True
    restricted_visibility: bool = False
    selected_patient_id: Optional[str] = None
    filters: Dict[str, Any] = field(default_factory=lambda: {
        "patient_id": None,
        "date_from": None,
        "date_to": None,
        "keyword": "",
    })