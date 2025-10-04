from carelog_json_mvp.app.ui.pages.patients_page import render as render_patients
from carelog_json_mvp.app.ui.pages.logs_page import render as render_logs

_registry = [
    {"title": "Patients", "render": render_patients, "help": "Create / edit / list patients"},
    {"title": "Logs", "render": render_logs, "help": "Create logs, search & edit"},
]