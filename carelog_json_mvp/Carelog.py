"""
CareLog Streamlit entrypoint (Carelog.py)

Place this file at the top of the 'carelog_json_mvp' folder.

Run from parent directory:
    streamlit run carelog_json_mvp/Carelog.py

Or run from inside 'carelog_json_mvp':
    streamlit run Carelog.py
"""

from __future__ import annotations
import sys
import pathlib
import streamlit as st

PKG_DIR = pathlib.Path(__file__).resolve().parent
PARENT = PKG_DIR.parent
for p in (PKG_DIR, PARENT):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

try:
    from app.ui.state import UiState, ROLE_ADMIN, ROLE_STAFF, ROLE_PATIENT
    from app.ui.pages import patients_page, logs_page
except ImportError:
    from carelog_json_mvp.app.ui.state import UiState, ROLE_ADMIN, ROLE_STAFF, ROLE_PATIENT
    from carelog_json_mvp.app.ui.pages import patients_page, logs_page


def _init_ui_state() -> UiState:
    if "ui" not in st.session_state:
        st.session_state["ui"] = UiState()
    return st.session_state["ui"]


def _render_sidebar(ui: UiState) -> None:
    st.sidebar.title("CareLog")

    if "role" not in st.session_state:
        st.session_state["role"] = ui.role

    role = st.sidebar.selectbox(
        "Current Role",
        options=[ROLE_STAFF, ROLE_ADMIN, ROLE_PATIENT],
        key="role"
    )
    ui.role = role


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
