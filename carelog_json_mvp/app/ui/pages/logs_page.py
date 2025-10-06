from __future__ import annotations
import streamlit as st
from datetime import date
from typing import Dict, Any, List

from carelog_json_mvp.app.ui.state import UiState, ROLE_PATIENT
from carelog_json_mvp.app.ui import api_adapter as api


def _log_card(row: Dict[str, Any]) -> None:
    """Small, readable card for a single log row."""
    with st.container(border=True):
        st.markdown(
            f"**Date**: {row.get('date', '')}  \n"
            f"**Recorded by**: {row.get('recorded_by', '')}  \n"
            f"**Mood**: {row.get('mood', '-')}, **Eating**: {row.get('eating', '-')}, "
            f"**Pain**: {row.get('pain_level', '-')}, **Diagnoses**: {', '.join(row.get('diagnoses', []) or [])}"
        )
        story = (row.get("story_notes") or "").strip()
        if story:
            st.write(story)

        meta = []
        if row.get("consent_obtained") is False:
            meta.append("NO CONSENT")
        scope = row.get("visibility_scope")
        if scope:
            meta.append(f"visibility={scope}")
        if meta:
            st.caption(" / ".join(meta))


def _patient_only_filter(logs: List[Dict[str, Any]], patient_id: str | None) -> List[Dict[str, Any]]:
    """
    Patient role may only see: consented logs AND non-authorised-only scope,
    and (if selected) only for the chosen patient_id.
    """
    out: List[Dict[str, Any]] = []
    for lg in logs:
        if not lg.get("consent_obtained", False):
            continue
        if lg.get("visibility_scope") == "authorised_only":
            continue
        if patient_id and lg.get("patient_id") != patient_id:
            continue
        out.append(lg)
    return out


def render(ui: UiState) -> None:
    """Logs page with role-aware behavior."""
    st.subheader("Logs")

    # --- Filters row ---
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        df = st.date_input("From", value=ui.filters.get("date_from"))
    with col2:
        dt = st.date_input("To", value=ui.filters.get("date_to"))
    with col3:
        keyword = st.text_input("Keyword (story/notes)", value=ui.filters.get("keyword") or "")

    # Patient selector (for staff/admin) or fixed self (for patient)
    patients = api.list_patients()  # <-- make sure your api exposes this
    patient_options = [{"label": f"{p.get('name','')} ({p.get('id','')})", "value": p.get("id")} for p in (patients or [])]

    pid_default = ui.filters.get("patient_id")
    if ui.is_patient():
        # For patient role, keep the selected patient (if your UI binds it) or hide control.
        # If you want to lock to the first/only patient for demo, uncomment next two lines:
        # if not pid_default and patient_options:
        #     pid_default = patient_options[0]["value"]
        st.selectbox("Patient", options=[pid_default] if pid_default else [None], index=0, disabled=True)
    else:
        st.selectbox(
            "Patient",
            options=[opt["value"] for opt in patient_options] if patient_options else [None],
            format_func=lambda v: next((o["label"] for o in patient_options if o["value"] == v), "None"),
            key="__pid_select__",
        )
        if "__pid_select__" in st.session_state:
            pid_default = st.session_state["__pid_select__"]

    # Persist filters back to ui state
    ui.filters["patient_id"] = pid_default
    ui.filters["date_from"] = df
    ui.filters["date_to"] = dt
    ui.filters["keyword"] = keyword

    st.divider()

    # ---------- ROLE-GUARDED: CREATE FORM ----------
    if ui.is_patient():
        # Patients cannot create/edit clinical logs.
        st.info("As a Patient, you can view your consented logs only. Creating or editing logs is restricted to Care Staff.")
    else:
        st.markdown("### Create today's log")

        with st.form("create_log_form"):
            c1, c2, c3 = st.columns(3)
            with c1:
                mood = st.selectbox("Mood", ["Happy", "Neutral", "Sad", "Anxious", "Angry", "Tired"], index=1)
            with c2:
                eating = st.selectbox("Eating", ["Normal", "Less", "More", "None"], index=0)
            with c3:
                pain_level = st.number_input("Pain (0–10)", min_value=0, max_value=10, step=1, value=0)

            diagnoses = st.text_input("Diagnoses (comma separated)", value="")
            story = st.text_area("Story / Notes", value="", height=120)

            submitted = st.form_submit_button("Save")
            if submitted:
                payload = {
                    "patient_id": pid_default,
                    "mood": mood.lower(),  # backend expects lowercase per your previous validation
                    "eating": eating,
                    "pain_level": int(pain_level),
                    "diagnoses": [d.strip() for d in diagnoses.split(",") if d.strip()],
                    "story_notes": story,
                    "consent_obtained": True,                # fixed minimal privacy behavior
                    "visibility_scope": "authorised_only",   # or "public_demo" if you prefer
                    "date": None,
                }
                try:
                    saved = api.create_daily_log(payload)  # <-- existing adapter
                    if saved:
                        st.success("Log created successfully.")
                    else:
                        st.error("Failed to create log.")
                except Exception as e:
                    st.error(f"Error: {e}")

    st.divider()

    # ---------- RESULTS ----------
    st.markdown("### Results")

    try:
        logs = api.search_logs(
            date_from=df,
            date_to=dt,
            keyword=keyword,
            patient_id=pid_default
        )
    except Exception as e:
        st.error(f"Search error: {e}")
        logs = []

    if ui.is_patient():
        logs = _patient_only_filter(logs, pid_default)

    if not logs:
        st.warning("No results.")
        return

    for row in logs:
        _log_card(row)

if __name__ == "__main__":
    import streamlit as st
    from carelog_json_mvp.app.ui.state import UiState

    st.set_page_config(page_title="CareLog · Logs", layout="wide")

    # Share the same UI state across pages
    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()

    # Render the same content as when called from the main app
    render(st.session_state["ui"])