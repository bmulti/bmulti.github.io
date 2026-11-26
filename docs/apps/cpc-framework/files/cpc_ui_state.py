# ui_state.py
# -*- coding: utf-8 -*-
"""Small backward-compatible helpers for persistent application UI state.

Existing applications do not need to use this module. Apps can adopt the
helpers one at a time. Missing/corrupt state never prevents startup.
"""
project = "Python"
description = "Persistent application UI state"
named = 'User Interface state'
version = "3"
import json
from pathlib import Path

# ── CC Dispatcher start signal ───────────────────────────────────────────────
# Intentionally tiny.  This common module never imports Dispatcher code and
# never starts registration work inside the application process.
try:
    import builtins as _cc_builtins
    import os as _cc_os
    import sys as _cc_sys
    import time as _cc_time

    if not getattr(_cc_builtins, "_cc_dispatcher_start_sent", False):
        _cc_main = _cc_sys.modules.get("__main__")
        _cc_app_file = getattr(_cc_main, "__file__", "") if _cc_main else ""

        if _cc_app_file:
            _cc_queue_dir = Path(r"x:\shared\cc_registry\pending_events")
            if _cc_queue_dir.is_dir():
                _cc_pid = _cc_os.getpid()
                _cc_now_ns = _cc_time.time_ns()
                _cc_event = {
                    "event": "start",
                    "app_file": str(Path(_cc_app_file).resolve()),
                    "pid": _cc_pid,
                    "time_ns": _cc_now_ns,
                }
                _cc_tmp = _cc_queue_dir / f".start_{_cc_pid}_{_cc_now_ns}.tmp"
                _cc_final = _cc_queue_dir / f"start_{_cc_pid}_{_cc_now_ns}.json"
                _cc_tmp.write_text(
                    json.dumps(_cc_event, ensure_ascii=False),
                    encoding="utf-8",
                )
                _cc_tmp.replace(_cc_final)
                _cc_builtins._cc_dispatcher_start_sent = True
except Exception:
    pass
# ── end CC Dispatcher start signal ──────────────────────────────────────────



DEFAULT_STATE = {
    "last_tab": "",
    "last_subtab": "",
    "last_record_id": "",
    "window_width": None,
    "window_height": None,
    "window_title": "",
    "ui_theme_name": "",
    "ui_density": "",
}


def load_json_dict(path, defaults=None):
    data = dict(defaults or {})
    try:
        p = Path(path)
        if p.is_file():
            raw = json.loads(p.read_text(encoding="utf-8"))
            if isinstance(raw, dict):
                data.update(raw)
    except Exception:
        pass
    return data


def save_json_dict(path, data):
    try:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(p)
        return True
    except Exception:
        return False


def get_ui_state(config):
    """Read state from a config dict with safe defaults."""
    state = dict(DEFAULT_STATE)
    if isinstance(config, dict):
        for key in state:
            if key in config:
                state[key] = config.get(key)
    return state


def update_ui_state(config, **values):
    """Update only recognized state keys and return the same config dict."""
    if not isinstance(config, dict):
        config = {}
    for key, value in values.items():
        if key in DEFAULT_STATE:
            config[key] = value
    return config


def select_tab_by_text(notebook, label):
    """Select a tab by displayed label. Returns True on success."""
    if not notebook or not label:
        return False
    try:
        for tab_id in notebook.tabs():
            if notebook.tab(tab_id, "text") == label:
                notebook.select(tab_id)
                return True
    except Exception:
        pass
    return False


def current_tab_text(notebook):
    try:
        current = notebook.select()
        return str(notebook.tab(current, "text") or "")
    except Exception:
        return ""


# Standalone instructional window. Imported utility functions are unchanged.
if __name__ == "__main__":
    import sys as _guide_sys
    from cpc_helper_guide import launch as _launch_helper_guide
    _launch_helper_guide("state", _guide_sys.modules["__main__"], __file__)
