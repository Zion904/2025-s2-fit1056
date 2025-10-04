import streamlit as st

def header(title: str, help_text: str = ""):
    st.subheader(title, help=help_text)

def success(msg: str):
    st.success(msg, icon="✅")

def warn(msg: str):
    st.warning(msg, icon="⚠️")

def error(msg: str):
    st.error(msg, icon="⛔")

def _norm_patient_id(p: dict) -> str | None:
    return p.get("patient_id") or p.get("id")

def patient_card(p: dict):
    with st.container(border=True):
        pid = _norm_patient_id(p)
        st.write(f"**{p.get('name','(unnamed)')}** · ID: `{pid}`")
        meta = []
        if p.get("age") is not None: meta.append(f"{p['age']} yrs")
        if p.get("gender"): meta.append(p["gender"])
        if p.get("cultural_notes"): meta.append(p["cultural_notes"])
        if meta:
            st.caption(" / ".join(meta))

def _norm_log_date(lg: dict) -> str | None:
    return lg.get("log_date") or lg.get("date")

def log_card(log: dict):
    with st.container(border=True):
        st.write(f"**{_norm_log_date(log)}** · by `{log.get('recorded_by','?')}`")
        st.write(f"Mood: {log.get('mood','-')} | Eating: {log.get('eating') or log.get('appetite','-')} | Pain: {log.get('pain_level','-')}")
        diag = log.get("diagnoses") or log.get("diagnosis_tags")
        if diag:
            st.caption("Diagnoses: " + ", ".join(diag))
        story = log.get("story_notes") or log.get("story")
        if story:
            st.write(story)
        st.caption(
            f"Consent: {'Yes' if log.get('consent_obtained') else 'No'} · "
            f"Visibility: {log.get('visibility_scope') or ('authorised_only' if log.get('restricted_visibility') else 'public_demo')}"
        )