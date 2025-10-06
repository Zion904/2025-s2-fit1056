from __future__ import annotations
import streamlit as st

from carelog_json_mvp.app.ui.state import UiState, ROLE_ADMIN, ROLE_STAFF, ROLE_PATIENT
from carelog_json_mvp.app.ui.pages import patients_page, logs_page


def _init_ui_state() -> UiState:
    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()
    return st.session_state["ui"]


def _render_sidebar(ui: UiState) -> None:
    st.sidebar.title("CareLog")

    # --- set default once, then rely on session_state thereafter ---
    if "role" not in st.session_state:
        st.session_state["role"] = ui.role  # initial default (e.g., "Care Staff")

    # Bind to a key; DO NOT pass a dynamic `index=` every rerun
    role = st.sidebar.selectbox(
        "Current Role",
        options=[ROLE_STAFF, ROLE_ADMIN, ROLE_PATIENT],
        key="role"
    )

    # Keep UiState in sync with the widget
    ui.role = role

    st.sidebar.write("")
    st.sidebar.caption("Explain privacy & data minimisation in README.")


def main() -> None:
    st.set_page_config(page_title="CareLog", layout="wide")
    ui = _init_ui_state()
    _render_sidebar(ui)

    tabs = st.tabs(["Patients", "Logs"])
    with tabs[0]:
        patients_page.render(ui)
    with tabs[1]:
        logs_page.render(ui)


if __name__ == "__main__":
    main()