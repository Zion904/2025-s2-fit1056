import streamlit as st
from carelog_json_mvp.app.ui.state import UiState, ROLES
from carelog_json_mvp.app.ui.components import header
from carelog_json_mvp.app.ui.pages import _registry

st.set_page_config(page_title="CareLog MVP", page_icon="🩺", layout="wide")

if "ui" not in st.session_state:
    st.session_state["ui"] = UiState()
ui = st.session_state["ui"]

with st.sidebar:
    st.title("CareLog")
    ui.role = st.selectbox("Current Role", ROLES, index=ROLES.index(ui.role))
    st.caption("UI-only role selection (no real login).")
    ui.consent_obtained = st.toggle("Consent Obtained", value=ui.consent_obtained)
    ui.restricted_visibility = st.toggle("Restricted Visibility", value=ui.restricted_visibility)
    st.divider()
    st.caption("Explain privacy & data minimisation in README.")

tabs = [p["title"] for p in _registry]
tab_objs = st.tabs(tabs)

for tab, page_def in zip(tab_objs, _registry):
    with tab:
        header(page_def["title"], page_def.get("help",""))
        page_def["render"](ui)