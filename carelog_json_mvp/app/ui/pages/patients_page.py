from __future__ import annotations
import streamlit as st
from typing import Dict, Any, List

from carelog_json_mvp.app.ui.state import UiState
from carelog_json_mvp.app.ui.state import ROLE_PATIENT
from carelog_json_mvp.app.ui import api_adapter as api


def _patient_card(p: Dict[str, Any]) -> None:
    with st.container(border=True):
        st.markdown(f"**{p.get('name','Unnamed')}** · ID: `{p.get('id','')}`")
        age = p.get("age")
        if age is not None:
            st.caption(f"{age} yrs")
        notes = (p.get("cultural_notes") or "").strip()
        if notes:
            st.write(notes)


def render(ui: UiState) -> None:
    st.subheader("Patients")

    # Left: list all patients (or you can filter for patient role to only show self)
    try:
        patients = api.list_patients()  # <-- ensure your adapter exposes this
    except Exception as e:
        st.error(f"Failed to load patients: {e}")
        patients = []

    st.markdown("### All Patients")
    if not patients:
        st.info("No patients yet.")
    else:
        for p in patients:
            _patient_card(p)

    # Right: Create/Edit form (hidden for Patient role)
    st.markdown("### Create / Edit")
    if ui.is_patient():
        st.info("As a Patient, this page is read-only. Please contact Care Staff for updates.")
        return

    with st.form("patient_form"):
        name = st.text_input("Name", value="")
        gender = st.selectbox("Gender", ["", "Male", "Female", "Other"], index=0)
        age = st.number_input("Age", min_value=0, max_value=120, value=0, step=1)
        notes = st.text_area("Cultural / Social notes (e.g., language, diet)", value="", height=120)

        submitted = st.form_submit_button("Save")
        if submitted:
            payload = {
                "name": name.strip(),
                "age": int(age),
                "gender": gender or None,
                "cultural_notes": notes,
            }
            try:
                # Replace with your actual adapter function if different
                saved = api.create_or_update_patient(payload)
                if saved:
                    st.success("Saved.")
                else:
                    st.error("Save failed.")
            except AttributeError:
                # fallback if your adapter only has create_patient()
                try:
                    saved = api.create_patient(payload)
                    if saved:
                        st.success("Saved.")
                    else:
                        st.error("Save failed.")
                except Exception as e:
                    st.error(f"Error: {e}")
            except Exception as e:
                st.error(f"Error: {e}")

if __name__ == "__main__":
    import streamlit as st
    from carelog_json_mvp.app.ui.state import UiState

    st.set_page_config(page_title="CareLog · Patients", layout="wide")

    # Share the same UI state across pages
    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()

    # Render the same content as when called from the main app
    render(st.session_state["ui"])