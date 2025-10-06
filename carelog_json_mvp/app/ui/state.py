from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Dict, Any

# --- Role constants for clarity across pages ---
ROLE_ADMIN = "Admin"
ROLE_STAFF = "Care Staff"
ROLE_PATIENT = "Patient"


@dataclass
class UiState:
    """
    UI-only state holder (not persisted).
    """
    # current UI role — chosen from the left sidebar dropdown (no real auth)
    role: str = ROLE_STAFF

    # feature flags (you can keep or ignore; not shown in sidebar now)
    flags: Dict[str, Any] = field(default_factory=lambda: {
        "consent_obtained": True,        # default consent
        "restricted_visibility": False,  # default visibility scope is public_demo
    })

    # cross-page filters
    filters: Dict[str, Any] = field(default_factory=lambda: {
        "patient_id": None,
        "date_from": None,
        "date_to": None,
        "keyword": "",
    })

    # convenience helpers for role checks
    def is_admin(self) -> bool:
        return self.role == ROLE_ADMIN

    def is_staff(self) -> bool:
        return self.role == ROLE_STAFF

    def is_patient(self) -> bool:
        return self.role == ROLE_PATIENT