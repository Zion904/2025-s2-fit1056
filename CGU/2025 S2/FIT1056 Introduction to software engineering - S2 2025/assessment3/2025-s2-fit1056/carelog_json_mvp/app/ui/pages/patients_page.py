import streamlit as st
from typing import Dict, Any
from carelog_json_mvp.app.ui.components import patient_card, success, warn
from carelog_json_mvp.app.ui.state import UiState
from carelog_json_mvp.app.ui import api_adapter as api

def _patient_form(default: Dict[str, Any] | None = None) -> Dict[str, Any] | None:
    with st.form("patient_form", clear_on_submit=False):
        name = st.text_input("Name", value=(default or {}).get("name", ""))
        gender = st.selectbox("Gender", ["", "Male", "Female", "Other"],
                              index=["","Male","Female","Other"].index((default or {}).get("gender","")))
        age = st.number_input("Age", min_value=0, max_value=130, value=int((default or {}).get("age", 0)))
        notes = st.text_area("Cultural notes", value=(default or {}).get("cultural_notes", ""))
        submitted = st.form_submit_button("Save")
        if submitted:
            if not name.strip():
                st.warning("Name is required.")
                st.stop()
            return {
                "patient_id": (default or {}).get("patient_id"),
                "name": name.strip(),
                "gender": gender or None,
                "age": int(age) if age else None,
                "cultural_notes": notes.strip(),
            }
    return None

def render(ui: UiState):
    st.caption("Editable for Admin / Care Staff. Patient role is read-only.")
    can_edit = ui.role in ("Admin", "Care Staff")

    cols = st.columns([2,1])
    with cols[0]:
        st.markdown("### All Patients")
        patients = api.list_patients()
        if not patients:
            warn("No patients yet.")
        else:
            for p in patients:
                patient_card(p)
    with cols[1]:
        if can_edit:
            st.markdown("### Create / Edit")
            data = _patient_form()
            if data:
                saved = api.upsert_patient(data)
                pid = saved.get("patient_id") or saved.get("id")
                success(f"Saved: {saved.get('name')} (ID={pid})")
                st.rerun()
        else:
            st.info("Current role cannot edit.")

if __name__ == "__main__":
    import streamlit as st
    from carelog_json_mvp.app.ui.state import UiState

    # Reuse the same session-scoped UI state
    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()

    # Render the same Patients view
    render(st.session_state["ui"])