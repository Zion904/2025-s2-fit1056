import streamlit as st
from datetime import date
from typing import Optional, Dict, Any, List
from carelog_json_mvp.app.ui.state import UiState
from carelog_json_mvp.app.ui.components import log_card, success, error, warn
from carelog_json_mvp.app.ui import api_adapter as api

MOODS = ['Happy', 'Neutral', 'Sad', 'Anxious', 'Angry', 'Tired']
EATING = ["Good", "Normal", "Poor", "NPO"]

def _norm_patient_id(p: Dict[str, Any]) -> str | None:
    return p.get("patient_id") or p.get("id")

def _patient_picker(patients: List[Dict], key="patient_picker") -> Optional[str]:
    options = ["(Select patient)"] + [f"{p['name']} · {_norm_patient_id(p)}" for p in patients]
    sel = st.selectbox("Patient", options, key=key)
    if sel == "(Select patient)":
        return None
    return sel.split("·")[-1].strip()

def _log_form(ui: UiState, default: Dict[str, Any] | None = None) -> Dict[str, Any] | None:
    with st.form("log_form", clear_on_submit=False):
        mood = st.selectbox("Mood", MOODS, index=(MOODS.index(default["mood"]) if default and default.get("mood") in MOODS else 1))
        eating = st.selectbox("Eating", EATING, index=(EATING.index(default["eating"]) if default and default.get("eating") in EATING else 1))
        pain = st.slider("Pain (0–10)", min_value=0, max_value=10, value=int(default.get("pain_level",0)) if default else 0)
        diagnoses = st.text_input("Diagnoses (comma-separated)", value=", ".join(default.get("diagnoses", [])) if default else "")
        story_notes = st.text_area("Story / cultural / social notes", value=default.get("story_notes","") if default else "", height=140)
        date_str = st.date_input("Date", value=date.today()).isoformat()
        submitted = st.form_submit_button("Save log")
        if submitted:
            if not (0 <= pain <= 10):
                error("Pain must be between 0 and 10.")
                st.stop()
            return {
                "patient_id": default.get("patient_id") if default else None,
                "date": date_str,
                "mood": mood,
                "appetite": eating,                 # adapter maps -> eating
                "pain_level": int(pain),
                "diagnosis_tags": [t.strip() for t in diagnoses.split(",") if t.strip()],
                "story": story_notes.strip(),
                "author_role": ui.role,
                "consent_obtained": ui.consent_obtained,
                "restricted_visibility": ui.restricted_visibility,
            }
    return None

def render(ui: UiState):
    patients = api.list_patients()
    if not patients:
        warn("Please create patients first.")
        return

    st.markdown("### Create log")
    cols = st.columns([1,2])
    with cols[0]:
        pid = _patient_picker(patients, key="for_create")
    with cols[1]:
        st.caption("On save, data is persisted by backend.")

    if pid:
        data = _log_form(ui, default={"patient_id": pid})
        if data:
            data["patient_id"] = pid
            saved = api.create_daily_log(data)
            # log_card expects normalised fields; adapter returns backend's raw log
            success(f"Saved log for {saved.get('log_date') or saved.get('date')}")
            st.rerun()

    st.divider()
    st.markdown("### Search logs")
    fcols = st.columns(4)
    with fcols[0]:
        ui.filters["patient_id"] = _patient_picker(patients, key="for_filter")
    with fcols[1]:
        ui.filters["date_from"] = st.date_input("From", value=None, key="df", format="YYYY-MM-DD")
    with fcols[2]:
        ui.filters["date_to"] = st.date_input("To", value=None, key="dt", format="YYYY-MM-DD")
    with fcols[3]:
        ui.filters["keyword"] = st.text_input("Keyword", value=ui.filters.get("keyword",""))

    if st.button("Search"):
        df = ui.filters["date_from"].isoformat() if ui.filters["date_from"] else None
        dt = ui.filters["date_to"].isoformat() if ui.filters["date_to"] else None
        logs = api.search_logs(
            patient_id=ui.filters["patient_id"],
            date_from=df,
            date_to=dt,
            keyword=ui.filters.get("keyword","").strip()
        )
        if not logs:
            warn("No results.")
        else:
            for row in logs:
                log_card(row)

if __name__ == "__main__":
    import streamlit as st
    from carelog_json_mvp.app.ui.state import UiState

    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()

    render(st.session_state["ui"])