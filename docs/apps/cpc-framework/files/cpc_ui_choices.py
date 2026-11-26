# cpc_ui_choices.py
# -*- coding: utf-8 -*-


version = "47"
project = "python"
description = "Shared comprehensive universal untility for all TK apps"
named = 'UI Choices'
note = "Configures shared application interface choices"
guide_file = "ui-choices.html"
further  =  """Shared, backward-compatible UI Choices panel for cc_theme applications.

Applications may keep their existing UI Choices implementation.  New or
migrated applications can attach this component to an existing ttk.Frame/tab.
The caller's config dict is updated in-place using the long-standing common
keys (ui_theme_name, ui_density, appearance, window_title, window_width,
window_height, last_tab, last_subtab, last_record_id).
"""
"""
Ref	 Setting	Line numbers
1	Density names	137–138
2	Ultra Compact values	139–143
3	Compact values	144–147
4	Normal values	148–151
5	Spacious values	152–155
6	Notebook tab padding applied 798–800

"""

file_name = __file__.replace("\\", "/").rsplit("/", 1)[-1]

import base64
import copy
import getpass
import glob
import html as html_lib
import importlib
import io
import shutil
import subprocess
import tempfile
import traceback
import zipfile
import collections
import difflib
import colorsys
import hashlib
import inspect
import json
import math
import os
import platform
import queue
import threading
import time
import re
import socket
import sys
import tkinter as tk
import webbrowser
from datetime import datetime
from pathlib import Path
from tkinter import font as tkfont
from tkinter import filedialog, messagebox, simpledialog, ttk
from urllib.parse import unquote, urlparse

try:
    from PIL import Image, ImageTk, ImageGrab
except Exception:
    Image = None
    ImageTk = None
    ImageGrab = None

LANGUAGES = {
    'en': 'English',
    'zh': 'Chinese',
    'hi': 'Hindi',
    'es': 'Spanish',
    'ar': 'Arabic',
    'fr': 'French',
    'bn': 'Bengali',
    'pt': 'Portuguese',
    'id': 'Indonesian',
    'ur': 'Urdu',
    'ru': 'Russian',
    'sw': 'Swahili',
    'de': 'German',
    'es-MX': 'Mexican-Spanish',
    'ja': 'Japanese',
    'pa': 'Punjabi',
    'fa': 'Persian',
    'mr': 'Marathi',
    'te': 'Telugu',
    'tr': 'Turkish',
    'ha': 'Hausa',
    'ta': 'Tamil',
    'vi': 'Vietnamese',
    'yue': 'Cantonese',
    'ko': 'Korean',
    'tl': 'Tagalog',
    'ms': 'Malay',
    'jw': 'Javanese',
    'it': 'Italian',
    'gu': 'Gujarati',
    'th': 'Thai',
    'am': 'Amharic',
    'kn': 'Kannada',
    'yo': 'Yoruba',
    'ps': 'Pashto',
    'my': 'Myanmar',
    'uk': 'Ukrainian',
    'ml': 'Malayalam',
    'su': 'Sundanese',
    'pl': 'Polish',
    'uz': 'Uzbek',
    'ne': 'Nepali',
    'sd': 'Sindhi',
    'ro': 'Romanian',
    'nl': 'Dutch',
    'so': 'Somali',
    'mg': 'Malagasy',
    'az': 'Azerbaijani',
    'ceb': 'Cebuano',
    'ln': 'Lingala',
    'af': 'Afrikaans',
    'km': 'Khmer',
    'si': 'Sinhala',
    'sn': 'Shona',
    'kk': 'Kazakh',
    'as': 'Assamese',
    'hu': 'Hungarian',
    'el': 'Greek',
    'ht': 'Haitian Creole',
    'cs': 'Czech',
    'ca': 'Catalan',
    'sr': 'Serbian',
    'sv': 'Swedish',
    'he': 'Hebrew',
    'tg': 'Tajik',
    'tk': 'Turkmen',
    'sq': 'Albanian',
    'lo': 'Lao',
    'hy': 'Armenian',
    'bg': 'Bulgarian',
    'hr': 'Croatian',
    'bo': 'Tibetan',
    'da': 'Danish',
    'fi': 'Finnish',
    'no': 'Norwegian',
    'sk': 'Slovak',
    'tt': 'Tatar',
    'be': 'Belarusian',
    'mn': 'Mongolian',
    'ka': 'Georgian',
    'lt': 'Lithuanian',
    'bs': 'Bosnian',
    'gl': 'Galician',
    'mk': 'Macedonian',
    'lv': 'Latvian',
    'sl': 'Slovenian',
    'ba': 'Bashkir',
    'et': 'Estonian',
    'cy': 'Welsh',
    'eu': 'Basque',
    'lb': 'Luxembourgish',
    'nn': 'Nynorsk',
    'yi': 'Yiddish',
    'mt': 'Maltese',
    'is': 'Icelandic',
    'mi': 'Maori',
    'oc': 'Occitan',
    'br': 'Breton',
    'fo': 'Faroese',
    'haw': 'Hawaiian',
    'sa': 'Sanskrit',
    'la': 'Latin',
}

# LANGUAGES = {
#     'en': 'English',
#     'zh': 'Chinese',
#     'de': 'German',
#     'es': 'Spanish',
#     'ru': 'Russian',
#     'ko': 'Korean',
#     'fr': 'French',
#     'ja': 'Japanese',
#     'pt': 'Portuguese',
#     'tr': 'Turkish',
#     'pl': 'Polish',
#     'ca': 'Catalan',
#     'nl': 'Dutch',
#     'ar': 'Arabic',
#     'sv': 'Swedish',
#     'it': 'Italian',
#     'id': 'Indonesian',
#     'hi': 'Hindi',
#     'fi': 'Finnish',
#     'vi': 'Vietnamese',
#     'he': 'Hebrew',
#     'uk': 'Ukrainian',
#     'el': 'Greek',
#     'ms': 'Malay',
#     'cs': 'Czech',
#     'ro': 'Romanian',
#     'da': 'Danish',
#     'hu': 'Hungarian',
#     'ta': 'Tamil',
#     'no': 'Norwegian',
#     'th': 'Thai',
#     'ur': 'Urdu',
#     'hr': 'Croatian',
#     'bg': 'Bulgarian',
#     'lt': 'Lithuanian',
#     'la': 'Latin',
#     'mi': 'Maori',
#     'ml': 'Malayalam',
#     'cy': 'Welsh',
#     'sk': 'Slovak',
#     'te': 'Telugu',
#     'fa': 'Persian',
#     'lv': 'Latvian',
#     'bn': 'Bengali',
#     'sr': 'Serbian',
#     'az': 'Azerbaijani',
#     'sl': 'Slovenian',
#     'kn': 'Kannada',
#     'et': 'Estonian',
#     'mk': 'Macedonian',
#     'br': 'Breton',
#     'eu': 'Basque',
#     'is': 'Icelandic',
#     'hy': 'Armenian',
#     'ne': 'Nepali',
#     'mn': 'Mongolian',
#     'bs': 'Bosnian',
#     'kk': 'Kazakh',
#     'sq': 'Albanian',
#     'sw': 'Swahili',
#     'gl': 'Galician',
#     'mr': 'Marathi',
#     'pa': 'Punjabi',
#     'si': 'Sinhala',
#     'km': 'Khmer',
#     'sn': 'Shona',
#     'yo': 'Yoruba',
#     'so': 'Somali',
#     'af': 'Afrikaans',
#     'oc': 'Occitan',
#     'ka': 'Georgian',
#     'be': 'Belarusian',
#     'tg': 'Tajik',
#     'sd': 'Sindhi',
#     'gu': 'Gujarati',
#     'am': 'Amharic',
#     'yi': 'Yiddish',
#     'lo': 'Lao',
#     'uz': 'Uzbek',
#     'fo': 'Faroese',
#     'ht': 'Haitian Creole',
#     'ps': 'Pashto',
#     'tk': 'Turkmen',
#     'nn': 'Nynorsk',
#     'mt': 'Maltese',
#     'sa': 'Sanskrit',
#     'lb': 'Luxembourgish',
#     'my': 'Myanmar',
#     'bo': 'Tibetan',
#     'tl': 'Tagalog',
#     'mg': 'Malagasy',
#     'as': 'Assamese',
#     'tt': 'Tatar',
#     'haw': 'Hawaiian',
#     'ln': 'Lingala',
#     'ha': 'Hausa',
#     'ba': 'Bashkir',
#     'jw': 'Javanese',
#     'su': 'Sundanese',
#     'yue': 'Cantonese',
#     'ceb': 'Cebuano',
#     'es-MX':'Mexican-Spanish'
# }

LANGUAGE_CODE_RE = re.compile(r"[a-z]{2,3}(?:-[a-z]{2,3})?$")

APP_TITLE = "UI Choices"
APP_CONFIG_FILE = "ui_choices_global.json"
GLOBAL_CONFIG_FILE = r"ui_choices_global.json"
APP_GUIDE_ROOT = r""
APP_GUIDE_POSTER_ROOT = r""
APP_JSON_ROOT = r""      # one spelling, used everywhere
APP_SUPPORT_URL = "https://bmulti.github.io/portfolio/"
ABOUT_SPLASH_HEIGHT = 180
ABOUT_POSTER_WORK_PX = 1600      # large posters are reduced once to this size for display
ABOUT_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp")
DEFAULT_MONGO_URI = "mongodb://127.0.0.1:27017/"
MONGO_URI_EXAMPLE = DEFAULT_MONGO_URI
DEFAULT_GLOBAL_CONFIG = {
    "version": 1,
    "ui_theme_name": "Graphite",
    "ui_density": "Normal",
    "window_title": APP_TITLE,
    "window_width": 1180,
    "window_height": 760,
    "last_tab": "UI Choices",
    "last_subtab": "",
    "last_record_id": "",
    "app_guide_root": APP_GUIDE_ROOT,
    "splash_duration_ms": 2000,
    "ui_defaults": {
        "ui_theme_name": "Graphite",
        "ui_density": "Normal",
        "font_family": "Segoe UI",
        "font_size": 10,
        "interface_font": "Segoe UI",
        "reading_font": "Segoe UI",
        "monospace_font": "Consolas",
        "font_size_percent": 100,
    },
    "startup": {
        "splash_duration_ms": 2000,
        "splash_timeout_ms": 6000,
        "splash_height": 400,
        "preload_gateway": True,
    },
    "about": {
        "app_guide_root": APP_GUIDE_ROOT,
        "app_json_root": APP_JSON_ROOT,
        "poster_root": APP_GUIDE_POSTER_ROOT,
        "fallback_poster": "mrBmulti.png",
        "support_url": APP_SUPPORT_URL,
    },
    "gateway": {
        "active_catalogue_mode": "developer",
    },
    "catalogue_modes": {
        "user": {"exclude_source_files": True},
        "developer": {"exclude_source_files": False},
    },
    "gateway_storage": {
        "catalogue_backend": "mongo",
        "mongo_uri": DEFAULT_MONGO_URI,
        "mongo_database": "code",
        "mongo_entries_collection": "gateway_entries",
        "mongo_activity_collection": "gateway_activity",
    },
    "gateway_behaviour": {
        "double_click_launch": True,
        "hide_sets_by_default": True,
        "recent_limit": 10,
        "overwrite_directory": "",
        "overwrite_history_directory": "",
    },
    "performance": {
        "lazy_optional_tabs": True,
        "load_sets_when_selected": True,
        "scan_details_when_selected": True,
        "action_history_limit": 1000,
    },
    "applications": {},
}

# ---------------------------------------------------------------------------
# Locations.  Relative defaults (GLOBAL_CONFIG_FILE, APP_GUIDE_ROOT, ...) are never
# resolved against the current working directory, which changes with every shortcut,
# IDE and scheduled task.  They are resolved beside the module and the running
# application instead - the same place cpc_ui_theme looks for its baseline file.
# ---------------------------------------------------------------------------
def _module_dir():
    try:
        return Path(__file__).resolve().parent
    except Exception:
        return Path.cwd()


MODULE_DIR = _module_dir()
CC_LIB_DIR = str(MODULE_DIR)
if CC_LIB_DIR not in sys.path:
    sys.path.insert(0, CC_LIB_DIR)


def _import_first(*names):
    """First importable module of several names (modules were renamed with a cpc_ prefix)."""
    for name in names:
        try:
            return importlib.import_module(name)
        except Exception:
            continue
    return None


_gateway_module = _import_first("cpc_gateway_controller", "gateway_controller")
GatewayController = getattr(_gateway_module, "GatewayController", None)
_default_ui_theme = _import_first("cpc_ui_theme", "ui_theme")
_default_ui_state = _import_first("cpc_ui_state", "ui_state")

_URL_RE = re.compile(r"^[a-z][a-z0-9+.-]*://", re.I)
_DRIVE_RE = re.compile(r"^[A-Za-z]:[\\/]")


def _bundle_dir():
    meipass = getattr(sys, "_MEIPASS", None)
    return Path(meipass) if meipass else MODULE_DIR


def _app_dir():
    """Folder of the running application (may differ from this module's folder)."""
    try:
        main_file = getattr(sys.modules.get("__main__"), "__file__", "") or ""
        if main_file:
            return Path(main_file).resolve().parent
    except Exception:
        pass
    return MODULE_DIR


def user_data_dir():
    """Writable per-user folder for the local copy of the global config."""
    try:
        if sys.platform.startswith("win"):
            base = os.environ.get("LOCALAPPDATA") or (Path.home() / "AppData" / "Local")
        elif sys.platform == "darwin":
            base = Path.home() / "Library" / "Application Support"
        else:
            base = os.environ.get("XDG_DATA_HOME") or (Path.home() / ".local" / "share")
        return Path(base) / "cpc_ui_choices"
    except Exception:
        return Path(tempfile.gettempdir()) / "cpc_ui_choices"


def _unique_paths(paths):
    seen, out = set(), []
    for path in paths:
        key = os.path.normcase(str(path))
        if key not in seen:
            seen.add(key)
            out.append(path)
    return out


def _path_anchors():
    """Where a relative default is looked for, best first (working directory is last resort)."""
    return _unique_paths([_bundle_dir(), MODULE_DIR, MODULE_DIR.parent, _app_dir(), _app_dir().parent, Path.cwd()])


def resolve_path(value, anchors=None):
    r"""Absolute Path for a configured location; None for an empty value.  Never raises.

    Absolute paths and file: URIs are used as given.  A relative path (or one with a root
    but no drive, like \shared\x) is searched under the anchors; the first place it exists
    wins, otherwise this module's own folder is the canonical location. When a Config
    directory has been selected, relative paths resolve directly from that directory.
    """
    text = str(value or "").strip()
    if not text:
        return None
    try:
        if text.lower().startswith("file:"):
            local = unquote(urlparse(text).path)
            if re.match(r"^/[A-Za-z]:", local):
                local = local[1:]
            text = local
        path = Path(text).expanduser()
        if path.is_absolute() and (os.name != "nt" or path.drive):
            return path
        relative = Path(text.lstrip("\\/"))
        if anchors is None:
            config_directory = _saved_config_directory()
            if config_directory is not None:
                return (config_directory / relative).resolve()
        places = list(anchors) if anchors else _path_anchors()
        for anchor in places:
            candidate = anchor / relative
            try:
                if candidate.exists():
                    return candidate
            except Exception:
                continue
        return places[0] / relative
    except Exception:
        return Path(text)


def resolve_guide_root(value):
    """Guide root as a URL: http(s)/file URLs unchanged, local folders become file: URLs."""
    text = str(value or "").strip() or APP_GUIDE_ROOT
    if _URL_RE.match(text) and not _DRIVE_RE.match(text):
        return text
    path = resolve_path(text)
    try:
        return path.as_uri().rstrip("/") + "/"
    except Exception:
        return text


def _safe_int(value, default, minimum=None):
    try:
        number = int(float(str(value).strip()))
    except Exception:
        number = default
    return max(minimum, number) if minimum is not None else number


FALLBACK_THEMES = ("Graphite", "Pastel Blue", "Pastel Green", "Pastel Purple")
FALLBACK_DENSITIES = ("Ultra Compact", "Compact", "Normal", "Spacious")
FALLBACK_DENSITY_VALUES = {
    # Density scale shifted down one level. Ultra Compact is approximately half
    # the former Ultra Compact spacing; Compact uses the former Ultra Compact
    # values; Normal uses the former Compact values; Spacious uses former Normal.
    "Ultra Compact": {
        "button_padding": (2, 1), "tab_padding": (4, 2), "selected_tab_padding": (5, 3),
        "entry_padding": 1, "tree_rowheight": 10, "tree_heading_padding": (2, 2),
    },
    "Compact": {
        "button_padding": (3, 2), "tab_padding": (7, 4), "selected_tab_padding": (9, 5),
        "entry_padding": 2, "tree_rowheight": 20, "tree_heading_padding": (3, 4),
    },
    "Normal": {
        "button_padding": (5, 3), "tab_padding": (10, 5), "selected_tab_padding": (12, 6),
        "entry_padding": 3, "tree_rowheight": 22, "tree_heading_padding": (4, 5),
    },
    "Spacious": {
        "button_padding": (7, 4), "tab_padding": (14, 8), "selected_tab_padding": (17, 10),
        "entry_padding": 5, "tree_rowheight": 26, "tree_heading_padding": (6, 7),
    },
}

# COMMON_IDENTITY_V1
_UI_CHOICES_LAUNCH_TIME = datetime.now()


CONFIG_ENV_VAR = "CPC_UI_CHOICES_CONFIG"        # optional explicit location of the global file
IO_TIMEOUT_SECONDS = 3.0                          # longest we wait for one config read/write
_BLOCK_SECONDS = 90.0                             # skip a location that timed out for this long
_BLOCKED = {}
_GLOBAL_STATUS = {"path": "", "source": "defaults", "saved_to": "", "notes": []}


class _IOTimeout(Exception):
    pass


def global_config_status():
    """Where the global config came from / went to, and anything that went wrong."""
    return dict(_GLOBAL_STATUS, notes=list(_GLOBAL_STATUS["notes"]))


def _note(message):
    notes = _GLOBAL_STATUS["notes"]
    notes.append(f"{datetime.now():%H:%M:%S} {message}")
    del notes[:-8]


def _io_timeout():
    try:
        return max(0.2, float(os.environ.get("CPC_UI_CHOICES_IO_TIMEOUT", IO_TIMEOUT_SECONDS)))
    except Exception:
        return IO_TIMEOUT_SECONDS


def _guarded(function, timeout=None):
    """Run function() with a time limit, so a dead network drive cannot freeze start-up."""
    box = {}

    def run():
        try:
            box["value"] = function()
        except BaseException as exc:                       # re-raised below, in the caller
            box["error"] = exc

    worker = threading.Thread(target=run, daemon=True, name="UIChoicesConfigIO")
    worker.start()
    worker.join(timeout if timeout is not None else _io_timeout())
    if worker.is_alive():
        raise _IOTimeout()
    if "error" in box:
        raise box["error"]
    return box.get("value")


def _blocked(path):
    return time.monotonic() < _BLOCKED.get(os.path.normcase(str(path)), 0.0)


def _block(path):
    _BLOCKED[os.path.normcase(str(path))] = time.monotonic() + _BLOCK_SECONDS
    _note(f"{path} did not answer in time - skipped for {int(_BLOCK_SECONDS)} s")


def _read_text_raw(path):
    return Path(path).read_text(encoding="utf-8-sig")


def _write_text_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():                                     # keep the last good file as .bak
        try:
            if isinstance(json.loads(_read_text_raw(path)), dict):
                shutil.copy2(path, path.with_suffix(path.suffix + ".bak"))
        except Exception:
            pass
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)


def _config_file_name():
    return Path(str(GLOBAL_CONFIG_FILE)).name or "ui_choices_global.json"


def _local_copy_path():
    return user_data_dir() / _config_file_name()


def _config_directory_file():
    return user_data_dir() / "config_directory.json"


def _saved_config_directory():
    """Restore the chosen folder; the preference is relative to this module."""
    try:
        data = json.loads(_config_directory_file().read_text(encoding="utf-8"))
        value = str(data.get("directory") or "").strip() if isinstance(data, dict) else ""
        if not value:
            return None
        directory = Path(value).expanduser()
        return (directory if directory.is_absolute() else MODULE_DIR / directory).resolve()
    except Exception:
        return None


def _save_config_directory(directory):
    """Remember the chosen folder independently so it can be found on next launch."""
    try:
        directory = Path(directory).expanduser().resolve()
        try:
            value = os.path.relpath(directory, MODULE_DIR)
        except ValueError:  # Windows drives cannot be represented relative to each other
            value = str(directory)
        _write_text_atomic(_config_directory_file(), json.dumps({"directory": value}, indent=2))
        return True
    except Exception as exc:
        _note(f"could not remember config directory: {type(exc).__name__}: {exc}")
        return False


def _relative_local_directory(value, config_directory):
    """Store local directories relative to Config; leave non-file URLs unchanged."""
    text = str(value or "").strip()
    if not text:
        return text
    if _URL_RE.match(text) and not text.lower().startswith("file:") and not _DRIVE_RE.match(text):
        return text
    if text.lower().startswith("file:"):
        parsed = urlparse(text)
        text = unquote(parsed.path)
        if parsed.netloc:
            text = f"//{parsed.netloc}{text}"
        if os.name == "nt" and re.match(r"^/[A-Za-z]:", text):
            text = text[1:]
    path = Path(text).expanduser()
    if not path.is_absolute():
        return text
    try:
        return os.path.relpath(path, Path(config_directory).resolve())
    except ValueError:  # Keep a working path when an external drive is selected
        return str(path)


def _unsynced_marker():
    return _local_copy_path().with_name(_config_file_name() + ".unsynced")


def _same(a, b):
    return os.path.normcase(str(a)) == os.path.normcase(str(b))


def global_config_candidates(for_write=False):
    """Locations of the global config, best first.

    Reading: explicit env override, then the saved Config directory (if selected), then
    beside the running application and this module, then the per-user local copy.
    Writing prefers the saved Config directory when selected, otherwise this module's
    folder, and never the read-only PyInstaller bundle.
    """
    configured = str(GLOBAL_CONFIG_FILE)
    paths = []
    env = os.environ.get(CONFIG_ENV_VAR, "").strip()
    if env:
        paths.append(resolve_path(env, anchors=_path_anchors()))
    explicit = Path(configured).expanduser()
    if explicit.is_absolute() and (os.name != "nt" or explicit.drive):
        paths.append(explicit)
    else:
        relative = Path(configured.lstrip("\\/"))
        selected_directory = _saved_config_directory()
        if selected_directory is not None:
            paths.append(selected_directory / relative)
        order = (MODULE_DIR, _app_dir()) if for_write else (_app_dir(), _bundle_dir(), MODULE_DIR)
        paths.extend(anchor / relative for anchor in order)
    paths.append(_local_copy_path())
    paths = _unique_paths(paths)
    if for_write:
        frozen = getattr(sys, "_MEIPASS", None)
        if frozen:
            paths = [p for p in paths if not str(p).startswith(str(frozen))]
    return paths


def global_config_path():
    """The file the global config is (or would be) read from and saved to."""
    known = _GLOBAL_STATUS.get("path")
    if known and _GLOBAL_STATUS.get("source") in ("primary", "alternate"):
        return Path(known)
    return global_config_candidates()[0]


def _probe(candidate):
    """('ok', dict) | ('missing', None) | ('bad', reason) | ('error', reason), time-limited."""
    def work():
        if not candidate.is_file():
            return ("missing", None)
        try:
            text = _read_text_raw(candidate)
        except Exception as exc:
            return ("error", f"{type(exc).__name__}: {exc}")
        try:
            data = json.loads(text)
        except ValueError as exc:
            return ("bad", f"not valid JSON ({exc})")
        return ("ok", data) if isinstance(data, dict) else ("bad", "top level is not an object")
    return _guarded(work)


def _quarantine(candidate, reason):
    """Move a damaged file aside (never delete it) so the next save cannot destroy it."""
    target = candidate.with_name(candidate.name + f".corrupt-{datetime.now():%Y%m%d-%H%M%S}")
    try:
        _guarded(lambda: candidate.replace(target))
        _note(f"{candidate.name} was damaged ({reason}); kept as {target.name}")
    except Exception:
        _note(f"{candidate.name} is damaged ({reason}) and could not be moved aside")


def _read_candidate(candidate):
    """Dict from candidate (or its .bak when damaged), or None.  Never raises."""
    if _blocked(candidate):
        return None
    try:
        state, value = _probe(candidate)
    except _IOTimeout:
        _block(candidate)
        return None
    except Exception as exc:
        _note(f"{candidate}: {type(exc).__name__}: {exc}")
        return None
    if state == "ok":
        return value
    if state in ("bad", "error"):
        if state == "bad":
            _quarantine(candidate, value)
        else:
            _note(f"{candidate}: {value}")
        backup = candidate.with_suffix(candidate.suffix + ".bak")
        try:
            b_state, b_value = _probe(backup)
            if b_state == "ok":
                _note(f"restored settings from {backup.name}")
                return b_value
        except Exception:
            pass
    return None


def _save_local_copy(text):
    """Best-effort local copy, so settings survive an unreachable shared folder."""
    try:
        target = _local_copy_path()
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file() or target.read_text(encoding="utf-8") != text:
            _write_text_atomic(target, text)
        return True
    except Exception:
        return False


def _sync_pending(data):
    """Push settings that were saved only locally while the shared folder was unreachable."""
    try:
        text = json.dumps(data, indent=2, ensure_ascii=False)
        for target in global_config_candidates(for_write=True):
            if _same(target, _local_copy_path()) or _blocked(target):
                continue
            try:
                _guarded(lambda t=target: _write_text_atomic(t, text))
            except _IOTimeout:
                _block(target)
                continue
            except Exception:
                continue
            try:
                _unsynced_marker().unlink()
            except Exception:
                pass
            _GLOBAL_STATUS.update(path=str(target), source="primary", saved_to=str(target))
            _note(f"settings saved earlier on this PC were copied to {target}")
            return True
    except Exception:
        pass
    return False


def _load_global_dict(path=None):
    """Raw dict from the first usable location; records where it came from."""
    explicit = bool(path)
    candidates = [Path(path)] if explicit else global_config_candidates()
    local = _local_copy_path()
    if not explicit:                       # an explicit-path load must not change the "in use" status
        _GLOBAL_STATUS.update(path=str(candidates[0]) if candidates else "", source="defaults")
    if not explicit and _unsynced_marker().is_file():
        # An earlier save could only reach the local copy, so it holds the newest settings.
        data = _read_candidate(local)
        if data is not None:
            _GLOBAL_STATUS.update(path=str(local), source="local copy (not yet synced)")
            _sync_pending(data)
            return data
    for index, candidate in enumerate(candidates):
        data = _read_candidate(candidate)
        if data is None:
            continue
        is_local = _same(candidate, local)
        if not explicit:
            _GLOBAL_STATUS.update(path=str(candidate),
                                  source="local copy" if is_local else ("primary" if index == 0 else "alternate"))
            if not is_local:
                _save_local_copy(json.dumps(data, indent=2, ensure_ascii=False))
        return data
    return {}


def _sanitize_config(config):
    """Replace wrong-typed sections (a damaged file) with the defaults."""
    for key, default in DEFAULT_GLOBAL_CONFIG.items():
        if isinstance(default, dict) and not isinstance(config.get(key), dict):
            config[key] = copy.deepcopy(default)
    return config


def _deep_update(base, updates):
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_update(base[key], value)
        else:
            base[key] = value
    return base


def load_global_config(path=None):
    """The global config merged over the defaults.  Never raises, never returns None."""
    try:
        return _load_global_config_impl(path)
    except Exception as exc:
        _note(f"load failed ({type(exc).__name__}: {exc}); using defaults")
        return _sanitize_config(json.loads(json.dumps(DEFAULT_GLOBAL_CONFIG)))


def _load_global_config_impl(path=None):
    config = json.loads(json.dumps(DEFAULT_GLOBAL_CONFIG))
    loaded = _load_global_dict(path)
    if isinstance(loaded, dict) and loaded:
        _deep_update(config, loaded)
    else:
        loaded = {}
    _sanitize_config(config)
    ui_defaults = config.setdefault("ui_defaults", {})
    startup = config.setdefault("startup", {})
    about = config.setdefault("about", {})
    for flat_key, section, section_key in (
        ("ui_theme_name", ui_defaults, "ui_theme_name"),
        ("ui_density", ui_defaults, "ui_density"),
        ("splash_duration_ms", startup, "splash_duration_ms"),
        ("app_guide_root", about, "app_guide_root"),
    ):
        loaded_section = loaded.get(
            "ui_defaults" if section is ui_defaults else "startup" if section is startup else "about",
            {},
        )
        if isinstance(loaded_section, dict) and section_key in loaded_section:
            config[flat_key] = section.get(section_key)
        elif flat_key in loaded:
            section[section_key] = config.get(flat_key)
        else:
            config[flat_key] = section.get(section_key, config.get(flat_key))
    try:
        config["splash_duration_ms"] = max(0, int(config.get("splash_duration_ms", 1000)))
    except Exception:
        config["splash_duration_ms"] = 1000
    startup["splash_duration_ms"] = config["splash_duration_ms"]
    try:
        startup["splash_timeout_ms"] = max(int(startup.get("splash_timeout_ms", 6000)), config["splash_duration_ms"])
    except Exception:
        startup["splash_timeout_ms"] = max(6000, config["splash_duration_ms"])
    config["app_guide_root"] = str(config.get("app_guide_root") or APP_GUIDE_ROOT).strip()
    about["app_guide_root"] = config["app_guide_root"]
    gateway_storage = config.setdefault("gateway_storage", {})
    if not str(gateway_storage.get("mongo_uri") or "").strip():
        gateway_storage["mongo_uri"] = DEFAULT_MONGO_URI
    return config


def _write_targets():
    """Where a save is attempted, in order: the file in use, then the write candidates."""
    order = []
    known = _GLOBAL_STATUS.get("path")
    frozen = getattr(sys, "_MEIPASS", None)
    if known and _GLOBAL_STATUS.get("source") in ("primary", "alternate") and not (frozen and str(known).startswith(str(frozen))):
        order.append(Path(known))
    order.extend(global_config_candidates(for_write=True))
    return _unique_paths(order)


def save_global_config(config, path=None):
    """Save atomically (keeping a .bak).  True if saved anywhere; never raises.

    Without an explicit path the save falls back from the shared location to an alternate
    folder and finally to a per-user local copy, so a read-only or unreachable folder never
    loses a change.  A save that only reached the local copy is synced later.
    """
    try:
        config.setdefault("ui_defaults", {})["ui_theme_name"] = config.get("ui_theme_name", "Graphite")
        config.setdefault("ui_defaults", {})["ui_density"] = config.get("ui_density", "Normal")
        config.setdefault("startup", {})["splash_duration_ms"] = max(0, int(config.get("splash_duration_ms", 1000)))
        config.setdefault("about", {})["app_guide_root"] = str(config.get("app_guide_root") or APP_GUIDE_ROOT).strip()
        text = json.dumps(config, indent=2, ensure_ascii=False)
    except Exception as exc:
        _note(f"save skipped: settings could not be prepared ({type(exc).__name__}: {exc})")
        return False
    explicit = bool(path)
    targets = [Path(path)] if explicit else _write_targets()
    local = _local_copy_path()
    for target in targets:
        if _blocked(target):
            continue
        try:
            _guarded(lambda t=target: _write_text_atomic(t, text))
        except _IOTimeout:
            _block(target)
            continue
        except Exception as exc:
            _note(f"could not save to {target}: {type(exc).__name__}: {exc}")
            continue
        _GLOBAL_STATUS["saved_to"] = str(target)
        if not explicit:
            if _same(target, local):
                try:                                          # newest settings exist only locally
                    _unsynced_marker().write_text("1", encoding="utf-8")
                except Exception:
                    pass
                _GLOBAL_STATUS.update(path=str(target), source="local copy (not yet synced)")
                _note("shared location unavailable: saved to the local copy; will sync later")
            else:
                _save_local_copy(text)
                try:
                    _unsynced_marker().unlink()
                except Exception:
                    pass
                first = global_config_candidates()[0]
                _GLOBAL_STATUS.update(path=str(target), source="primary" if _same(target, first) else "alternate")
        return True
    return False


def splash(app_file, data=None):
    """Show the splash without blocking; data may override startup values."""
    if _default_ui_theme is None:
        return False
    startup_data = dict(data or {})
    config = load_global_config()
    startup_config = config.get("startup", {}) if isinstance(config.get("startup"), dict) else {}
    # Preferred path: independent splash process.  Returns at once; the splash
    # closes itself when this app's main window is visible (after the minimum
    # time) or when the safety timeout expires.
    launcher = getattr(_default_ui_theme, "launch_app_splash", None)
    if callable(launcher):
        try:
            minimum_ms = int(startup_data.get("splash_duration_ms", startup_config.get("splash_duration_ms", 2000)))
            timeout_ms = int(startup_data.get("splash_timeout_ms", startup_config.get("splash_timeout_ms", 6000)))
            height = int(startup_data.get("splash_height", startup_config.get("splash_height", getattr(_default_ui_theme, "APP_SPLASH_HEIGHT", 400))))
            if launcher(app_file, min_ms=minimum_ms, timeout_ms=max(timeout_ms, minimum_ms), height=height) is not None:
                return True
        except Exception:
            pass
    # Fallback (older ui_theme, frozen build, spawn failure): original blocking splash.
    temporary_root = None
    try:
        temporary_root = tk.Tk()
        temporary_root.withdraw()
        duration_ms = int(startup_data.get("splash_duration_ms", startup_config.get("splash_duration_ms", config.get("splash_duration_ms", 1000))))
        height = int(startup_data.get("splash_height", startup_config.get("splash_height", getattr(_default_ui_theme, "APP_SPLASH_HEIGHT", 400))))
        splash_window = _default_ui_theme.show_app_splash(
            temporary_root,
            app_file,
            duration_ms=duration_ms,
            height=height,
            on_close=temporary_root.destroy,
        )
        if splash_window is None:
            temporary_root.destroy()
            return False
        temporary_root.mainloop()
        return True
    except Exception:
        try:
            if temporary_root is not None and temporary_root.winfo_exists():
                temporary_root.destroy()
        except Exception:
            pass
        return False


AUTO_THEME_DEFAULTS = {
    "enabled": False, "mode": "os", "light": "", "dark": "",
    "day_start": "07:00", "night_start": "19:00",
}


def os_prefers_dark():
    """True if the operating system is set to dark, False if light, None if unknown."""
    try:
        if sys.platform.startswith("win"):
            import winreg
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                return winreg.QueryValueEx(key, "AppsUseLightTheme")[0] == 0
        if sys.platform == "darwin":
            done = subprocess.run(["defaults", "read", "-g", "AppleInterfaceStyle"],
                                  capture_output=True, text=True, timeout=5)
            return "dark" in done.stdout.lower()
        done = subprocess.run(["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                              capture_output=True, text=True, timeout=5)
        if done.returncode == 0 and done.stdout.strip():
            return "dark" in done.stdout.lower()
        gtk = os.environ.get("GTK_THEME", "")
        if gtk:
            return "dark" in gtk.lower()
    except Exception:
        pass
    return None


def _clock_minutes(text, default):
    match = re.fullmatch(r"\s*(\d{1,2}):(\d{2})\s*", str(text or ""))
    if match:
        hours, minutes = int(match.group(1)), int(match.group(2))
        if hours < 24 and minutes < 60:
            return hours * 60 + minutes
    return default


def auto_theme_state(settings, now=None, os_dark=None):
    """Return ("light" | "dark", how it was decided) for auto day/night settings."""
    settings = settings if isinstance(settings, dict) else {}
    note = "time of day"
    if settings.get("mode", "os") == "os":
        dark = os_prefers_dark() if os_dark is None else os_dark
        if dark is not None:
            return ("dark" if dark else "light"), "operating system"
        note = "time of day - operating system setting not available"
    now = now or datetime.now()
    minute = now.hour * 60 + now.minute
    day = _clock_minutes(settings.get("day_start"), 7 * 60)
    night = _clock_minutes(settings.get("night_start"), 19 * 60)
    if day == night:
        light = True
    elif day < night:
        light = day <= minute < night
    else:  # night starts earlier in the clock than day (e.g. day 18:00, night 06:00)
        light = minute >= day or minute < night
    return ("light" if light else "dark"), note


def auto_theme_choice(config, now=None):
    """For applications at start-up: the theme auto day/night wants, or None if it is off.

        name = cpc_ui_choices.auto_theme_choice(config) or config.get("ui_theme_name")
    """
    settings = config.get("auto_theme") if isinstance(config, dict) else None
    if not isinstance(settings, dict) or not settings.get("enabled"):
        return None
    state, _how = auto_theme_state(settings, now)
    name = settings.get("dark" if state == "dark" else "light")
    return str(name) if name else None


class UIChoicesPanel(ttk.Frame):
    """Common UI Choices surface.

    It owns only standard presentation/state choices.  Application-specific
    settings belong in that application's Config tab.
    """

    def __init__(
        self,
        parent,
        *,
        window=None,
        config=None,
        theme_module=None,
        state_module=None,
        save_callback=None,
        on_apply=None,
        embedded=False,
        host_context=None,
        app_name="Application",
        default_window=(1180, 760),
        auto_pack=True,
    ):
        super().__init__(parent)
        if auto_pack:
            self.pack(fill="both", expand=True)

        self.window = window or parent.winfo_toplevel()
        self.config = config if isinstance(config, dict) else {}
        self.theme_module = theme_module if theme_module is not None else _default_ui_theme
        self._ensure_ultra_compact_density()
        self.state_module = state_module if state_module is not None else _default_ui_state
        self.save_callback = save_callback
        self.on_apply = on_apply
        self.embedded = bool(embedded)
        self.host_context = host_context or {}
        self.identity_locked = bool(self.host_context.get("identity_locked")) if isinstance(self.host_context, dict) else False
        self.app_name = str(app_name or "Application")
        self.default_window = tuple(default_window or (1180, 760))
        self.global_config = load_global_config()
        self._app_identity_context = self._discover_app_context()
        self._app_source = self._app_identity_context[0]
        _identity_meta = self._app_identity_context[1] if isinstance(self._app_identity_context[1], dict) else {}
        if self.app_name in ("", "Application", APP_TITLE):
            _discovered_name = str(
                _identity_meta.get("APP_TITLE")
                or _identity_meta.get("APP_NAME")
                or _identity_meta.get("app_name")
                or ""
            ).strip()
            if _discovered_name:
                self.app_name = _discovered_name

        appearance = self.config.get("appearance") if isinstance(self.config.get("appearance"), dict) else {}
        if appearance.get("theme") and not self.config.get("ui_theme_name"):
            self.config["ui_theme_name"] = appearance.get("theme")
        if appearance.get("density") and not self.config.get("ui_density"):
            self.config["ui_density"] = appearance.get("density")

        theme = self.config.get("ui_theme_name") or self.host_context.get("ui_theme_name") or self._default_theme()
        density = self.config.get("ui_density") or self.host_context.get("ui_density") or self._default_density()
        self.theme_var = tk.StringVar(master=self, value=self._normalize_theme(theme))
        self.theme_filter_var = tk.StringVar(master=self, value="")
        self.theme_number_var = tk.StringVar(master=self, value="")
        # Saved theme (what Revert returns to) and transient hover-preview state.
        self._saved_theme_name = self._normalize_theme(theme)
        self._hover_active = False
        self._hover_base = None
        self._hover_enter_id = None
        self._hover_leave_id = None
        # Auto day/night.
        self._auto_loading = True
        self._auto_last_state = None
        self._auto_after = None
        self._auto_now = None            # tests / simulations may set a datetime here
        self.auto_enabled_var = tk.BooleanVar(master=self, value=False)
        self.auto_mode_var = tk.StringVar(master=self, value="os")
        self.auto_light_var = tk.StringVar(master=self, value="")
        self.auto_dark_var = tk.StringVar(master=self, value="")
        self.auto_day_var = tk.StringVar(master=self, value="07:00")
        self.auto_night_var = tk.StringVar(master=self, value="19:00")
        self.auto_status_var = tk.StringVar(master=self, value="")
        self.auto_light_hint_var = tk.StringVar(master=self, value="")
        self.auto_dark_hint_var = tk.StringVar(master=self, value="")
        self._load_auto_vars()
        # Theme sub-tabs: Quick set -> All themes -> Build your own.
        self._palette_override = None          # live builder colours, not yet saved
        self._quick_tiles = {}
        self._quick_palettes = {}
        self.quick_note_var = tk.StringVar(master=self, value="")
        self.builder_hue_var = tk.DoubleVar(master=self, value=210)
        self.builder_sat_var = tk.DoubleVar(master=self, value=60)
        self.builder_accent_var = tk.DoubleVar(master=self, value=0)
        self.builder_mode_var = tk.StringVar(master=self, value="light")
        self.builder_name_var = tk.StringVar(master=self, value="")
        self.builder_status_var = tk.StringVar(master=self, value="")
        self.density_var = tk.StringVar(master=self, value=self._normalize_density(density))
        self.language_var = tk.StringVar(master=self, value=str(self.config.get("language") or "en"))
        self.language_display_var = tk.StringVar(master=self, value="")
        self.language_status_var = tk.StringVar(master=self, value="")
        self.language_files = {}
        self.language_edit_code = "en"
        ui_defaults = self.global_config.get("ui_defaults", {}) if isinstance(self.global_config.get("ui_defaults"), dict) else {}
        self.interface_font_var = tk.StringVar(
            master=self,
            value=str(appearance.get("interface_font") or ui_defaults.get("interface_font") or ui_defaults.get("font_family") or "Segoe UI"),
        )
        self.reading_font_var = tk.StringVar(
            master=self,
            value=str(appearance.get("reading_font") or ui_defaults.get("reading_font") or "Segoe UI"),
        )
        self.monospace_font_var = tk.StringVar(
            master=self,
            value=str(appearance.get("monospace_font") or ui_defaults.get("monospace_font") or "Consolas"),
        )
        self.font_size_percent_var = tk.StringVar(
            master=self,
            value=str(appearance.get("font_size_percent") or ui_defaults.get("font_size_percent") or 100),
        )
        self.window_width_var = tk.StringVar(master=self, value=str(self.config.get("window_width") or self.default_window[0]))
        self.window_height_var = tk.StringVar(master=self, value=str(self.config.get("window_height") or self.default_window[1]))
        self.window_title_var = tk.StringVar(master=self, value=str(self.config.get("window_title") or self.app_name))
        self.current_size_var = tk.StringVar(master=self, value="Current size: —")
        self.state_summary_var = tk.StringVar(master=self, value="")
        self.palette_summary_var = tk.StringVar(master=self, value="")
        self.mode_var = tk.StringVar(master=self, value="")
        self.identity_summary_var = tk.StringVar(master=self, value="")
        self.identity_heading_var = tk.StringVar(master=self, value="")
        self.identity_text = None
        self.identity_icon_image = None
        self.about_icon_image = None
        self.about_splash_image = None
        self.about_poster_image = None
        self.about_poster_source = None
        self._about_poster_size = None
        self._about_resize_after = None
        self._about_loaded = False
        self.about_font_size = 10
        try:
            about_family = tkfont.nametofont("TkDefaultFont", root=self.window).actual("family")
        except Exception:
            about_family = "Segoe UI"
        self.about_font_family = tk.StringVar(master=self, value=str(about_family or "Segoe UI"))
        self.about_details_text = None

        self._swatch_canvases = []
        self.screenshot_start_delay_var = tk.StringVar(master=self, value=str(self.config.get("screenshot_start_delay", 2)))
        self.screenshot_screen_delay_var = tk.StringVar(master=self, value=str(self.config.get("screenshot_screen_delay", 2)))
        self.screenshot_status_var = tk.StringVar(master=self, value="Ready")
        self._screenshot_queue = queue.Queue()
        self._screenshot_stop = threading.Event()
        self._screenshot_worker = None
        self._screenshot_orig_title = None
        self._screenshot_cache = collections.OrderedDict()   # decoded working copies, LRU
        self._screenshot_scaled_key = None                    # what the preview label shows now
        self._screenshot_show_after = None
        self._screenshot_pending = 0                          # background PNG saves in flight
        self._screenshot_finished = False
        self._screenshot_preview = None
        self._screenshot_paths = []
        self._build()
        self._install_about_tab(parent)
        self._schedule_notes_tab(parent)
        self.refresh_from_config()
        self.update_preview()
        self.capture_current_size(update_saved=False)
        self._sync_gateway_identity()

    def _ensure_ultra_compact_density(self):
        """Apply the shared reduced density scale to compatible theme modules."""
        values = getattr(self.theme_module, "DENSITIES", None) if self.theme_module else None
        if isinstance(values, dict):
            for density_name, density_values in FALLBACK_DENSITY_VALUES.items():
                values[density_name] = dict(density_values)

    # ------------------------------------------------------------------ build
    def _build(self):
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        header = ttk.Frame(self)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(16, 8))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="UI Choices", font=("TkDefaultFont", 15, "bold")).grid(row=0, column=0, sticky="w")
        ttk.Label(
            header,
            text=(
                "Common appearance and interface-state choices.  These settings change how the application "
                "looks and reopens; application-specific behaviour, folders and data sources belong under Config."
            ),
            justify="left",
            wraplength=1120,
        ).grid(row=1, column=0, sticky="ew", pady=(3, 0))

        self.ui_mode_book = ttk.Notebook(self)
        self.ui_mode_book.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 4))
        standard_tab = ttk.Frame(self.ui_mode_book)
        expert_tab = ttk.Frame(self.ui_mode_book)
        languages_tab = ttk.Frame(self.ui_mode_book)
        screenshots_tab = ttk.Frame(self.ui_mode_book)
        report_tab = ttk.Frame(self.ui_mode_book)
        self.ui_mode_book.add(standard_tab, text="Standard")
        self.ui_mode_book.add(expert_tab, text="Expert Appearance")
        self.ui_mode_book.add(languages_tab, text="Languages")
        self.ui_mode_book.add(screenshots_tab, text="Screenshots")
        self.ui_mode_book.add(report_tab, text="Report")
        self.screenshots_tab = screenshots_tab
        self.report_tab = report_tab
        self.ui_mode_book.bind("<<NotebookTabChanged>>", self._on_ui_mode_tab_changed, add=True)
        standard_tab.columnconfigure(0, weight=1)
        standard_tab.rowconfigure(0, weight=1)
        expert_tab.columnconfigure(0, weight=1)
        expert_tab.rowconfigure(0, weight=1)

        page_host = ttk.Frame(standard_tab)
        page_host.grid(row=0, column=0, sticky="nsew", padx=(6, 0), pady=6)
        page_host.columnconfigure(0, weight=1)
        page_host.rowconfigure(0, weight=1)

        self.ui_choices_canvas = tk.Canvas(
            page_host,
            highlightthickness=0,
            borderwidth=0,
            yscrollincrement=24,
        )
        self.ui_choices_canvas.grid(row=0, column=0, sticky="nsew")
        page_scroll = ttk.Scrollbar(page_host, orient="vertical", command=self.ui_choices_canvas.yview)
        page_scroll.grid(row=0, column=1, sticky="ns", padx=(7, 0))
        self.ui_choices_canvas.configure(yscrollcommand=page_scroll.set)

        body = ttk.Panedwindow(self.ui_choices_canvas, orient="horizontal")
        self.ui_choices_body = body
        self.ui_choices_body_window = self.ui_choices_canvas.create_window(
            (0, 0),
            window=body,
            anchor="nw",
        )
        body.bind("<Configure>", self._sync_ui_choices_page, add=True)
        self.ui_choices_canvas.bind("<Configure>", self._sync_ui_choices_page, add=True)
        self.bind_all("<MouseWheel>", self._scroll_ui_choices_page, add="+")
        self.bind_all("<Button-4>", self._scroll_ui_choices_page, add="+")
        self.bind_all("<Button-5>", self._scroll_ui_choices_page, add="+")

        left = ttk.Frame(body)
        right = ttk.Frame(body)
        body.add(left, weight=3)
        body.add(right, weight=4)
        left.columnconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=5)
        right.rowconfigure(1, weight=1)

        self._build_settings(left)
        self._build_sample(right)
        self._build_expert_tab(expert_tab)
        self._build_languages_tab(languages_tab)
        self._build_screenshots_tab(screenshots_tab)
        self._build_report_tab(report_tab)

        footer = ttk.Frame(self)
        footer.grid(row=2, column=0, sticky="ew", padx=18, pady=(4, 14))
        footer.columnconfigure(1, weight=1)
        ttk.Button(footer, text="Apply", command=self.apply).grid(row=0, column=0, sticky="w")
        ttk.Button(footer, text="Save", command=self.save).grid(row=0, column=1, sticky="w", padx=(8, 0))
        ttk.Button(footer, text="Restore Defaults", command=self.restore_defaults).grid(row=0, column=2, sticky="e")
        saved_subtab = str(self.config.get("last_subtab") or "")
        if saved_subtab:
            for tab_id in self.ui_mode_book.tabs():
                if self.ui_mode_book.tab(tab_id, "text") == saved_subtab:
                    self.ui_mode_book.select(tab_id)
                    break
        self.after_idle(self._sync_ui_choices_page)

    def _on_ui_mode_tab_changed(self, event=None):
        try:
            label = self.ui_mode_book.tab(self.ui_mode_book.select(), "text")
            self.config["last_subtab"] = str(label or "")
        except Exception:
            pass

    def _sync_ui_choices_page(self, event=None):
        try:
            canvas = self.ui_choices_canvas
            body = self.ui_choices_body
            width = max(1, canvas.winfo_width())
            height = max(canvas.winfo_height(), body.winfo_reqheight())
            canvas.itemconfigure(self.ui_choices_body_window, width=width, height=height)
            canvas.configure(scrollregion=(0, 0, width, height))
        except Exception:
            pass

    def _scroll_ui_choices_page(self, event):
        try:
            widget = self.window.winfo_containing(event.x_root, event.y_root)
            if isinstance(widget, (tk.Text, tk.Listbox, ttk.Treeview)):
                return None
            quick = getattr(self, "_quick_canvas", None)
            probe = widget
            while quick is not None and probe is not None:
                if probe is quick:
                    num = getattr(event, "num", None)
                    delta = int(getattr(event, "delta", 0) or 0)
                    step = -2 if (num == 4 or delta > 0) else 2
                    top, bottom = quick.yview()
                    if (step < 0 and top > 0.0) or (step > 0 and bottom < 1.0):
                        quick.yview_scroll(step, "units")
                    return "break"
                probe = getattr(probe, "master", None)
            current = widget
            inside_page = False
            while current is not None:
                if current in (self.ui_choices_canvas, self.ui_choices_body):
                    inside_page = True
                    break
                current = getattr(current, "master", None)
            if not inside_page:
                return None
            if getattr(event, "num", None) == 4:
                units = -3
            elif getattr(event, "num", None) == 5:
                units = 3
            else:
                delta = int(getattr(event, "delta", 0) or 0)
                if not delta:
                    return None
                units = -3 if delta > 0 else 3
            self.ui_choices_canvas.yview_scroll(units, "units")
            return "break"
        except Exception:
            return None

    # ----------------------------------------------------------- languages
    def _language_directory(self):
        """Translations belong beside the owning application, not UI Choices."""
        return Path(self._app_source).resolve().parent

    def _language_stem(self):
        return Path(self._app_source).stem

    def _language_path(self, code):
        return self._language_directory() / f"{self._language_stem()}.{code}.txt"

    def _build_languages_tab(self, parent):
        """Discover, select and edit per-application Notes translations."""
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)
        head = ttk.Frame(parent, padding=12)
        head.grid(row=0, column=0, sticky="ew")
        ttk.Label(head, text="Notes language", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        ttk.Label(head, text="Choose the Notes language below. Selecting a file in the editor does not change the language. "
                  "English (en) is the initial choice and the fallback.",
                  wraplength=900, justify="left").pack(anchor="w", pady=(4, 0))
        choice = ttk.Frame(head)
        choice.pack(fill="x", pady=(9, 0))
        ttk.Label(choice, text="Language").pack(side="left", padx=(0, 8))
        self.language_combo = ttk.Combobox(choice, textvariable=self.language_display_var, state="readonly", width=30)
        self.language_combo.pack(side="left")
        self.language_combo.bind("<<ComboboxSelected>>", self._language_changed)
        ttk.Label(choice, text="Saved for this application; English is used if unavailable").pack(side="left", padx=(12, 0))
        body = ttk.Panedwindow(parent, orient="horizontal")
        body.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 8))
        left = ttk.Frame(body)
        right = ttk.Frame(body)
        body.add(left, weight=2)
        body.add(right, weight=5)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        self.language_list = ttk.Treeview(left, columns=("code", "file"), show="headings", selectmode="browse")
        self.language_list.heading("code", text="Language")
        self.language_list.heading("file", text="File")
        self.language_list.column("code", width=115, anchor="w", stretch=False)
        self.language_list.column("file", width=210, anchor="w")
        self.language_list.grid(row=0, column=0, sticky="nsew")
        self.language_list.bind("<<TreeviewSelect>>", self._language_selected)
        controls = ttk.Frame(left)
        controls.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(controls, text="Refresh", command=self._refresh_languages).pack(side="left")
        ttk.Button(controls, text="Load File", command=self._language_import).pack(side="left", padx=(6, 0))
        ttk.Label(left, text="Select a file to edit (does not change the language)", wraplength=260).grid(
            row=2, column=0, sticky="w", pady=(8, 0))
        ttk.Label(left, text="To add a language: translate the English notes into app_name.code.txt, keeping [intro], [footer], and [tab:...] identifiers unchanged. Use Load File, then choose the language above. Ask ChatGPT to translate only the text, preserving Markdown links and section identifiers.", wraplength=310, justify="left").grid(
            row=3, column=0, sticky="w", pady=(12, 0))
        self.language_editor = tk.Text(right, wrap="none", undo=True, font=("Consolas", 10))
        self.language_editor.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(right, orient="vertical", command=self.language_editor.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.language_editor.configure(yscrollcommand=scroll.set)
        edit_controls = ttk.Frame(right)
        edit_controls.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(edit_controls, text="Save Translation", command=self._language_save).pack(side="left")
        ttk.Label(edit_controls, textvariable=self.language_status_var).pack(side="left", padx=(10, 0))
        self.language_editor.bind("<Control-s>", lambda _event: (self._language_save(), "break")[1])
        self._refresh_languages()

    def _refresh_languages(self):
        """Update available language choices and editing files independently."""
        pattern = LANGUAGE_CODE_RE
        folder = self._language_directory()
        stem = self._language_stem()
        files = {"en": self._language_path("en")}
        for path in folder.glob(f"{stem}.*.txt"):
            code = path.name[len(stem) + 1:-4].lower()
            if pattern.fullmatch(code):
                files[code] = path
        self.language_files = files
        selected = str(self.language_var.get() or "en").lower()
        if selected not in files:
            selected = "en"
        # Language selector is the only control that changes the active language.
        self.language_combo["values"] = tuple(f"{LANGUAGES.get(c, c.upper())} ({c})" for c in sorted(files, key=lambda c: (c != "en", LANGUAGES.get(c, c))))
        self.language_display_var.set(f"{LANGUAGES.get(selected, selected.upper())} ({selected})")
        self.language_var.set(selected)
        for child in self.language_list.get_children():
            self.language_list.delete(child)
        for code, path in sorted(files.items(), key=lambda item: (item[0] != "en", item[0])):
            label = f"{LANGUAGES.get(code, code.upper())} ({code})"
            description = path.name if path.is_file() else "Embedded English fallback"
            self.language_list.insert("", "end", iid=code, values=(label, description))
        edit_code = self.language_edit_code if self.language_edit_code in files else "en"
        self.language_list.selection_set(edit_code)
        self.language_list.see(edit_code)
        self._language_show_file(edit_code)

    def _language_show_file(self, code):
        """Load an editing file, without changing the active Notes language."""
        path = self.language_files.get(code)
        content = ""
        if path is not None and path.is_file():
            try:
                content = path.read_text(encoding="utf-8-sig")
            except OSError as exc:
                self.language_status_var.set(f"Cannot read: {exc}")
                return
        self.language_editor.delete("1.0", "end")
        self.language_editor.insert("1.0", content)
        self.language_editor.edit_modified(False)
        self.language_edit_code = code
        self.language_status_var.set(str(path or ""))

    def _language_selected(self, _event=None):
        """Selecting the file list only changes which translation is edited."""
        selected = self.language_list.selection()
        if not selected:
            return
        code = selected[0]
        if code == self.language_edit_code:
            return
        if self.language_editor.edit_modified():
            if not messagebox.askyesno("Unsaved translation", "Discard edits to the current translation?", parent=self.window):
                self.language_list.selection_set(self.language_edit_code)
                return
        self._language_show_file(code)

    def _language_changed(self, _event=None):
        """Save the one active language setting and refresh application Notes."""
        display = self.language_display_var.get()
        match = re.search(r"\(([a-z]{2,3}(?:-[a-z]{2,3})?)\)$", display, re.I)
        code = match.group(1).lower() if match else "en"
        if code not in self.language_files:
            code = "en"
        self.language_var.set(code)
        self.language_display_var.set(f"{LANGUAGES.get(code, code.upper())} ({code})")
        self.config["language"] = code
        self._save_config()
        self._refresh_app_notes()

    def _refresh_app_notes(self):
        """Find the owning notebook (Notes is not a parent of UI Choices)."""
        def visit(widget):
            refresh = getattr(widget, "_cpc_notes_refresh", None)
            if callable(refresh):
                refresh()
                return True
            for child in widget.winfo_children():
                if visit(child):
                    return True
            return False
        try:
            visit(self.window)
        except tk.TclError:
            pass

    def _language_import(self):
        chosen = filedialog.askopenfilename(parent=self.window, title="Load Notes language file",
                                             filetypes=(("Text files", "*.txt"), ("All files", "*.*")))
        if not chosen:
            return
        source = Path(chosen)
        match = re.fullmatch(re.escape(self._language_stem()) + r"\.([a-z]{2,3}(?:-[a-z]{2,3})?)\.txt", source.name, re.I)
        code = match.group(1).lower() if match else simpledialog.askstring(
            "Language code", "Enter language code (en, fr, ceb, yue, or en-us):", parent=self.window)
        code = str(code or "").lower().strip()
        if not LANGUAGE_CODE_RE.fullmatch(code):
            self.language_status_var.set("Invalid language code")
            return
        destination = self._language_path(code)
        if source.resolve() != destination.resolve() and destination.exists():
            if not messagebox.askyesno("Replace translation", f"Replace {destination.name}?", parent=self.window):
                return
        try:
            content = source.read_text(encoding="utf-8-sig")
            destination.write_text(content, encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Load File", str(exc), parent=self.window)
            return
        self.language_edit_code = code
        self._refresh_languages()

    def _language_save(self):
        code = self.language_edit_code
        if not LANGUAGE_CODE_RE.fullmatch(code):
            return
        target = self._language_path(code)
        try:
            target.write_text(self.language_editor.get("1.0", "end-1c"), encoding="utf-8")
        except OSError as exc:
            messagebox.showerror("Save Translation", str(exc), parent=self.window)
            return
        self.language_editor.edit_modified(False)
        self.language_status_var.set(f"Saved {target.name}")
        self._refresh_app_notes()
        self._refresh_languages()

    # -------------------------------------------------------- screenshots
    def _screenshot_folder(self):
        """Screenshots belong directly beside the owning application."""
        return Path(self._app_source).resolve().parent

    @staticmethod
    def _screenshot_slug(value):
        return re.sub(r"[^A-Za-z0-9_-]+", "_", str(value).strip()).strip("_") or "screen"

    def _screenshot_prefix(self):
        stem = self._screenshot_slug(Path(self._app_source).stem)
        name = self._screenshot_slug(self.app_name)
        return f"{stem}.{name}."

    def _build_screenshots_tab(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(1, weight=1)
        top = ttk.Frame(parent, padding=12)
        top.grid(row=0, column=0, sticky="ew")
        ttk.Label(top, text="Screen captures", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=0, columnspan=8, sticky="w")
        ttk.Label(top, text="Start delay (seconds)").grid(row=1, column=0, sticky="w", pady=(10, 4))
        ttk.Spinbox(top, from_=0, to=300, width=6, textvariable=self.screenshot_start_delay_var).grid(row=1, column=1, sticky="w", padx=(6, 18))
        ttk.Label(top, text="Between screens (seconds)").grid(row=1, column=2, sticky="w")
        ttk.Spinbox(top, from_=0, to=300, width=6, textvariable=self.screenshot_screen_delay_var).grid(row=1, column=3, sticky="w", padx=(6, 18))
        ttk.Button(top, text="Capture Current", command=lambda: self._screenshot_start(False)).grid(row=2, column=0, pady=6, sticky="w")
        ttk.Button(top, text="Capture All", command=lambda: self._screenshot_start(True)).grid(row=2, column=1, pady=6, sticky="w")
        ttk.Button(top, text="Stop", command=self._screenshot_cancel).grid(row=2, column=2, pady=6, sticky="w")
        ttk.Button(top, text="Refresh", command=self._screenshot_refresh).grid(row=2, column=3, pady=6, sticky="w")
        ttk.Label(top, textvariable=self.screenshot_status_var).grid(row=3, column=0, columnspan=8, sticky="w")
        ttk.Label(top, text=str(self._screenshot_folder()), wraplength=1000).grid(row=4, column=0, columnspan=8, sticky="w")

        body = ttk.Panedwindow(parent, orient="horizontal")
        body.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        left, right = ttk.Frame(body), ttk.Frame(body)
        body.add(left, weight=2)
        body.add(right, weight=5)
        left.columnconfigure(0, weight=1)
        left.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)
        self.screenshot_list = tk.Listbox(left, exportselection=False)
        self.screenshot_list.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.screenshot_list.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.screenshot_list.configure(yscrollcommand=scroll.set)
        self.screenshot_list.bind("<<ListboxSelect>>", self._screenshot_show)
        buttons = ttk.Frame(left)
        buttons.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        ttk.Button(buttons, text="Rename", command=self._screenshot_rename).pack(side="left")
        ttk.Button(buttons, text="Delete", command=self._screenshot_delete).pack(side="left", padx=6)
        ttk.Button(buttons, text="Open image", command=self._screenshot_open).pack(side="left")
        buttons2 = ttk.Frame(left)
        buttons2.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(buttons2, text="Open in Explorer", command=self._screenshot_explorer).pack(side="left")
        ttk.Button(buttons2, text="Copy image", command=self._screenshot_copy_image).pack(side="left", padx=6)
        buttons3 = ttk.Frame(left)
        buttons3.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        ttk.Button(buttons3, text="Attach config / version info", command=self._screenshot_attach_info).pack(side="left")
        self.screenshot_image_label = ttk.Label(right, text="Select a saved screenshot", anchor="center")
        self.screenshot_image_label.grid(row=0, column=0, sticky="nsew")
        self.screenshot_image_label.bind("<Configure>", self._screenshot_show_later)
        self._screenshot_refresh()
        self.after(100, self._screenshot_poll)

    def _screenshot_refresh(self, selected=None):
        """Re-read the folder and update the list in place.

        Only the entries that were added or removed are touched, so the list does not
        flash back to the top, the scroll position stays put, and the selection stays on
        the same file (or moves to `selected`, e.g. a new capture) instead of jumping to
        the first item.
        """
        listbox = self.screenshot_list
        folder = self._screenshot_folder()
        prefix = self._screenshot_prefix()
        paths = sorted(folder.glob(prefix + "*.png"), key=lambda p: p.name.casefold()) if folder.is_dir() else []
        old_names = list(listbox.get(0, "end"))
        new_names = [path.name for path in paths]
        self._screenshot_paths = paths

        current = listbox.curselection()
        kept_name = old_names[current[0]] if current and current[0] < len(old_names) else None
        kept_index = current[0] if current else 0
        top_name = None
        if old_names:
            try:
                top_name = old_names[listbox.nearest(0)]
            except (tk.TclError, IndexError):
                top_name = None

        if old_names != new_names:
            matcher = difflib.SequenceMatcher(None, old_names, new_names, autojunk=False)
            for tag, i1, i2, j1, j2 in reversed(matcher.get_opcodes()):
                if tag in ("replace", "delete"):
                    listbox.delete(i1, i2 - 1)
                if tag in ("replace", "insert"):
                    listbox.insert(i1, *new_names[j1:j2])
            if top_name in new_names:                      # keep what was at the top of the view
                listbox.yview(new_names.index(top_name))

        if new_names:
            if selected in new_names:
                chosen = new_names.index(selected)
            elif kept_name in new_names:
                chosen = new_names.index(kept_name)
            else:                                           # selected file was deleted/renamed
                chosen = min(kept_index, len(new_names) - 1)
            if tuple(listbox.curselection()) != (chosen,):
                listbox.selection_clear(0, "end")
                listbox.selection_set(chosen)
            listbox.activate(chosen)
            box = listbox.bbox(chosen)                      # None when scrolled out of view
            if box is None or box[1] < 0 or box[1] + box[3] > listbox.winfo_height():
                listbox.see(chosen)                         # scroll only if it is not fully visible
        else:
            listbox.selection_clear(0, "end")
        self._screenshot_show()

    def _screenshot_selected(self):
        chosen = self.screenshot_list.curselection()
        return self._screenshot_paths[chosen[0]] if chosen and chosen[0] < len(self._screenshot_paths) else None

    # Previews: decoding a large PNG and resizing it is the expensive part, so keep a small
    # LRU of decoded, size-capped working copies (keyed by path + mtime + size, so an edited
    # or replaced file is never shown stale) and remember which scaled picture is on screen.
    _SHOT_CACHE_LIMIT = 6
    _SHOT_WORK_MAX = (1920, 1200)

    @staticmethod
    def _fast_filter():
        return getattr(getattr(Image, "Resampling", Image), "BILINEAR")

    def _screenshot_source(self, path):
        """Return (cache key, working copy, original size) for a screenshot file."""
        stat = path.stat()
        key = (str(path), stat.st_mtime_ns, stat.st_size)
        hit = self._screenshot_cache.get(key)
        if hit is not None:
            self._screenshot_cache.move_to_end(key)
            return key, hit[0], hit[1]
        picture = Image.open(path)
        picture.load()                      # single-frame PNG: file is closed after load
        original = picture.size
        if picture.mode not in ("RGB", "RGBA"):
            picture = picture.convert("RGB")
        cap_w, cap_h = self._SHOT_WORK_MAX
        if picture.width > cap_w or picture.height > cap_h:
            factor = int(min(picture.width / cap_w, picture.height / cap_h))
            if factor >= 2:
                picture = picture.reduce(factor)        # exact integer box shrink: very fast
            if picture.width > cap_w or picture.height > cap_h:
                picture.thumbnail(self._SHOT_WORK_MAX, self._fast_filter(), reducing_gap=2.0)
        self._screenshot_cache[key] = (picture, original)
        while len(self._screenshot_cache) > self._SHOT_CACHE_LIMIT:
            self._screenshot_cache.popitem(last=False)
        return key, picture, original

    def _screenshot_forget(self, path):
        for key in [k for k in self._screenshot_cache if k[0] == str(path)]:
            self._screenshot_cache.pop(key, None)
        self._screenshot_scaled_key = None

    def _screenshot_show_later(self, _event=None):
        """Label resized: wait until the dragging settles, then redraw once."""
        if self._screenshot_show_after:
            try:
                self.after_cancel(self._screenshot_show_after)
            except Exception:
                pass
        self._screenshot_show_after = self.after(120, self._screenshot_show)

    def _screenshot_show(self, _event=None):
        if self._screenshot_show_after:
            try:
                self.after_cancel(self._screenshot_show_after)
            except Exception:
                pass
            self._screenshot_show_after = None
        path = self._screenshot_selected()
        if path is None or Image is None or ImageTk is None:
            self._screenshot_preview = None
            self._screenshot_scaled_key = None
            self.screenshot_image_label.configure(image="", text="Select a screenshot" if Image is not None else "Pillow is required for previews")
            return
        try:
            width = max(100, self.screenshot_image_label.winfo_width() - 16)
            height = max(100, self.screenshot_image_label.winfo_height() - 16)
            key, picture, original = self._screenshot_source(path)
            ratio = min(width / picture.width, height / picture.height, 1.0)
            size = (max(1, round(picture.width * ratio)), max(1, round(picture.height * ratio)))
            scaled_key = (key, size)
            if scaled_key == self._screenshot_scaled_key and self._screenshot_preview is not None:
                return                                  # exactly what is already on screen
            scaled = picture if size == picture.size else picture.resize(size, self._fast_filter(), reducing_gap=2.0)
            self._screenshot_preview = ImageTk.PhotoImage(scaled, master=self)
            self._screenshot_scaled_key = scaled_key
            self.screenshot_image_label.configure(image=self._screenshot_preview, text="")
        except Exception as exc:
            self._screenshot_preview = None
            self._screenshot_scaled_key = None
            self.screenshot_image_label.configure(image="", text=str(exc))

    def _screenshot_rename(self):
        path = self._screenshot_selected()
        if path is None:
            return
        from tkinter import simpledialog
        original = path.stem[len(self._screenshot_prefix()):]
        name = simpledialog.askstring("Rename screenshot", "Description / screen name:", initialvalue=original, parent=self.window)
        if name is None:
            return
        value = self._screenshot_slug(name)
        target = path.with_name(self._screenshot_prefix() + value + ".png")
        if target == path:
            return
        if target.exists():
            messagebox.showerror("Rename screenshot", "A screenshot already has that name", parent=self.window)
            return
        try:
            path.rename(target)
            self._screenshot_forget(path)
            self._screenshot_refresh(target.name)
        except OSError as exc:
            messagebox.showerror("Rename screenshot", str(exc), parent=self.window)

    def _screenshot_delete(self):
        path = self._screenshot_selected()
        if path is None or not messagebox.askyesno("Delete screenshot", f"Delete {path.name}?", parent=self.window):
            return
        try:
            path.unlink()
            self._screenshot_forget(path)
            self._screenshot_refresh()
        except OSError as exc:
            messagebox.showerror("Delete screenshot", str(exc), parent=self.window)

    def _screenshot_open(self):
        path = self._screenshot_selected()
        if path is not None:
            webbrowser.open(path.as_uri())

    def _screenshot_delay_values(self):
        try:
            start = max(0.0, min(300.0, float(self.screenshot_start_delay_var.get())))
            between = max(0.0, min(300.0, float(self.screenshot_screen_delay_var.get())))
        except ValueError:
            messagebox.showerror("Screenshots", "Enter valid delays in seconds", parent=self.window)
            return None
        self.config["screenshot_start_delay"] = start
        self.config["screenshot_screen_delay"] = between
        self._save_config()
        return start, between

    def _screenshot_notebook(self):
        """Find the application's outer notebook rather than a UI Choices example."""
        current = self.master
        while current is not None:
            if isinstance(current, ttk.Notebook):
                return current
            current = getattr(current, "master", None)
        return None

    def _screenshot_targets(self):
        notebook = self._screenshot_notebook()
        if notebook is None:
            return [("window", [])]
        targets = []

        def nested_notebooks(widget):
            result = []
            for child in widget.winfo_children():
                if isinstance(child, ttk.Notebook):
                    result.append(child)
                else:
                    result.extend(nested_notebooks(child))
            return result

        for tab in notebook.tabs():
            label = notebook.tab(tab, "text").strip() or "tab"
            route = [(notebook, tab)]
            if label == "UI Choices":
                targets.append((label, route))
                continue
            inner = nested_notebooks(notebook.nametowidget(tab))
            if not inner:
                targets.append((label, route))
            else:
                for subbook in inner:
                    for subtab in subbook.tabs():
                        sublabel = subbook.tab(subtab, "text").strip() or "tab"
                        targets.append((label + "_" + sublabel, route + [(subbook, subtab)]))
        return targets

    def _screenshot_start(self, all_tabs):
        if self._screenshot_worker is not None and self._screenshot_worker.is_alive():
            self.screenshot_status_var.set("Capture is already running")
            return
        if ImageGrab is None:
            messagebox.showerror("Screenshots", "Pillow ImageGrab is required", parent=self.window)
            return
        delays = self._screenshot_delay_values()
        if delays is None:
            return
        start_delay, between_delay = delays
        targets = self._screenshot_targets() if all_tabs else [("current", None)]
        notebook = self._screenshot_notebook()
        # Only "Capture All" drives the tabs itself, so only it restores them afterwards.
        # "Capture Current" leaves the user wherever they have navigated to.
        original = []
        if all_tabs:
            if notebook is not None:
                original.append((notebook, notebook.select()))
            for _label, route in targets:
                for book, tab in route or []:
                    if all(book is not old_book for old_book, _ in original):
                        original.append((book, book.select()))
        self._screenshot_stop.clear()
        self._screenshot_finished = False
        if all_tabs:
            self.screenshot_status_var.set(f"Scheduled {len(targets)} screen(s), starting in {start_delay:g} seconds")
        else:
            self.screenshot_status_var.set(
                f"Capturing the current screen in {start_delay:g} seconds - switch to the screen you want now")

        def pause(seconds, what):
            """Wait without blocking the UI, posting a countdown; True if stopped."""
            end = time.monotonic() + seconds
            while True:
                remaining = end - time.monotonic()
                if remaining <= 0:
                    return False
                self._screenshot_queue.put(("tick", what, max(1, math.ceil(remaining))))
                if self._screenshot_stop.wait(min(0.25, remaining)):
                    return True

        def worker():
            if pause(start_delay, "Capturing" if not all_tabs else "Starting capture"):
                self._screenshot_queue.put(("finish", original, True))
                return
            for index, (label, route) in enumerate(targets):
                if self._screenshot_stop.is_set():
                    break
                if route is not None:
                    self._screenshot_queue.put(("select", label, route))
                delay = between_delay if all_tabs else 0
                if pause(delay, f"Capturing {label}"):
                    break
                self._screenshot_queue.put(("capture", label, None))
                # Wait for the main thread to finish capture before selecting next tab.
                ack = threading.Event()
                self._screenshot_queue.put(("barrier", ack, None))
                while not ack.wait(0.05):
                    if self._screenshot_stop.is_set():
                        break
            self._screenshot_queue.put(("finish", original, self._screenshot_stop.is_set()))

        self._screenshot_worker = threading.Thread(target=worker, daemon=True, name="UIChoicesScreenshots")
        self._screenshot_worker.start()

    def _screenshot_countdown(self, what, seconds):
        """Show the countdown in the status line and the window title bar.

        The title bar is outside the captured area, and it stays visible while the
        user is on another screen, so the timer can be followed from anywhere.
        """
        self.screenshot_status_var.set(f"{what} in {seconds}s - switch to the screen you want now (Stop cancels)")
        try:
            if self._screenshot_orig_title is None:
                self._screenshot_orig_title = self.window.title()
            self.window.title(f"[{what} in {seconds}s]  {self._screenshot_orig_title}")
        except Exception:
            pass

    def _screenshot_restore_title(self):
        if self._screenshot_orig_title is not None:
            try:
                self.window.title(self._screenshot_orig_title)
            except Exception:
                pass
            self._screenshot_orig_title = None

    def _screenshot_cancel(self):
        self._screenshot_stop.set()
        self.screenshot_status_var.set("Stopping screenshot capture")

    def _screenshot_poll(self):
        try:
            for _ in range(12):
                try:
                    command, arg, extra = self._screenshot_queue.get_nowait()
                except queue.Empty:
                    break
                if command == "select":
                    for book, tab in extra:
                        try:
                            book.select(tab)
                        except tk.TclError:
                            pass
                    self.screenshot_status_var.set(f"Prepare {arg} for capture")
                elif command == "tick":
                    self._screenshot_countdown(arg, extra)
                elif command == "saved":
                    self._screenshot_pending = max(0, self._screenshot_pending - 1)
                    if extra:
                        self.screenshot_status_var.set(f"Capture failed ({arg}): {extra}")
                    else:
                        self._screenshot_refresh(arg)
                        self.screenshot_status_var.set(f"Captured {arg}")
                    if self._screenshot_finished and self._screenshot_pending == 0:
                        self.screenshot_status_var.set("Capture complete")
                elif command == "capture":
                    self._screenshot_restore_title()
                    if not self._screenshot_stop.is_set():
                        self._screenshot_take(arg)
                elif command == "barrier":
                    arg.set()
                elif command == "finish":
                    self._screenshot_restore_title()
                    for book, tab in reversed(arg):
                        try:
                            book.select(tab)
                        except tk.TclError:
                            pass
                    self._screenshot_finished = True
                    if extra:
                        self.screenshot_status_var.set("Stopped")
                    elif self._screenshot_pending == 0:
                        self.screenshot_status_var.set("Capture complete")
        finally:
            try:
                if self.winfo_exists():
                    self.after(100, self._screenshot_poll)
            except tk.TclError:
                pass

    def _screenshot_take(self, label):
        try:
            if label == "current":
                notebook = self._screenshot_notebook()
                if notebook is not None:
                    try:
                        label = notebook.tab(notebook.select(), "text").strip() or "current"
                        selected_page = notebook.nametowidget(notebook.select())
                        def active_nested(widget):
                            for child in widget.winfo_children():
                                if isinstance(child, ttk.Notebook):
                                    current = child.select()
                                    if current:
                                        return [child.tab(current, "text")] + active_nested(child.nametowidget(current))
                                result = active_nested(child)
                                if result:
                                    return result
                            return []
                        if label != "UI Choices":
                            nested = active_nested(selected_page)
                            if nested:
                                label += "_" + "_".join(nested)
                    except tk.TclError:
                        label = "current"
            
            self.window.update_idletasks()
            x, y = self.window.winfo_rootx(), self.window.winfo_rooty()
            width, height = self.window.winfo_width(), self.window.winfo_height()
            if width < 10 or height < 10:
                raise ValueError("Application window is not visible")
            folder = self._screenshot_folder()
            folder.mkdir(parents=True, exist_ok=True)
            target = folder / (self._screenshot_prefix() + self._screenshot_slug(label) + ".png")
            picture = ImageGrab.grab(bbox=(x, y, x + width, y + height), all_screens=True)
            # The grab must happen now (on the UI thread, with the right screen showing);
            # PNG encoding is the slow part, so it runs in the background.
            self._screenshot_pending += 1
            self.screenshot_status_var.set(f"Saving {target.name}")
            threading.Thread(target=self._screenshot_save_worker, args=(picture, target),
                             daemon=True, name="UIChoicesScreenshotSave").start()
        except Exception as exc:
            self.screenshot_status_var.set(f"Capture failed ({label}): {exc}")

    def _screenshot_save_worker(self, picture, target):
        error = None
        try:
            picture.save(target, "PNG", compress_level=3)
        except Exception as exc:
            error = str(exc)
        self._screenshot_queue.put(("saved", target.name, error))

    # ------------------------------------------------------------ auto day/night
    def _load_auto_vars(self):
        saved = self.config.get("auto_theme") if isinstance(self.config.get("auto_theme"), dict) else {}
        names = self._theme_names()

        def first(*candidates):
            for candidate in candidates:
                if candidate in names:
                    return candidate
            return names[0] if names else ""

        self._auto_loading = True
        try:
            self.auto_enabled_var.set(bool(saved.get("enabled", False)))
            self.auto_mode_var.set(saved.get("mode") if saved.get("mode") in ("os", "time") else "os")
            self.auto_light_var.set(str(saved.get("light") or first("Pastel Blue", "Paper White", "Light Ice")))
            self.auto_dark_var.set(str(saved.get("dark") or first("Deep Ocean", "Graphite", "Dark Charcoal")))
            self.auto_day_var.set(str(saved.get("day_start") or "07:00"))
            self.auto_night_var.set(str(saved.get("night_start") or "19:00"))
        finally:
            self._auto_loading = False
        self._auto_last_state = None

    def _auto_settings(self):
        def clock(var, default):
            value = str(var.get() or "").strip()
            return value if _clock_minutes(value, None) is not None else default
        return {
            "enabled": bool(self.auto_enabled_var.get()),
            "mode": self.auto_mode_var.get() if self.auto_mode_var.get() in ("os", "time") else "os",
            "light": self._normalize_theme(self.auto_light_var.get()),
            "dark": self._normalize_theme(self.auto_dark_var.get()),
            "day_start": clock(self.auto_day_var, "07:00"),
            "night_start": clock(self.auto_night_var, "19:00"),
        }

    def _store_auto_settings(self):
        try:
            self.config["auto_theme"] = self._auto_settings()
        except Exception:
            pass

    def _auto_theme_looks(self, theme):
        """'light' or 'dark' judged from the theme's page background."""
        try:
            bg = self._palette(theme, use_override=False)["bg"]
            r, g, b = (v / 65535 for v in self.winfo_rgb(bg))
            return "light" if (0.2126 * r + 0.7152 * g + 0.0722 * b) >= 0.4 else "dark"
        except Exception:
            return ""

    def _auto_update_hints(self):
        for var, theme, want in ((self.auto_light_hint_var, self.auto_light_var.get(), "light"),
                                 (self.auto_dark_hint_var, self.auto_dark_var.get(), "dark")):
            looks = self._auto_theme_looks(self._normalize_theme(theme))
            var.set("" if not looks or looks == want else f"looks {looks} - check")

    def _auto_status(self):
        settings = self._auto_settings()
        state, how = auto_theme_state(settings, now=self._auto_now)
        theme = settings["dark" if state == "dark" else "light"]
        label = self._theme_label(theme)
        if settings["mode"] == "os":
            seen = os_prefers_dark()
            detected = "not detected" if seen is None else ("dark" if seen else "light")
            line = f"Operating system setting: {detected}.  "
        else:
            line = ""
        if settings["enabled"]:
            self.auto_status_var.set(f"{line}Now: {state} ({how}) -> {label}")
        else:
            self.auto_status_var.set(f"{line}Off.  If switched on now: {state} ({how}) -> {label}")

    def _build_auto_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        intro = ttk.Label(
            parent, justify="left", wraplength=410,
            text="Pick one light and one dark theme. The application then switches between them by itself.",
        )
        intro.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))
        ttk.Checkbutton(parent, text="Switch theme automatically", variable=self.auto_enabled_var,
                        command=self._auto_toggled).grid(row=1, column=0, columnspan=3, sticky="w")
        ttk.Radiobutton(parent, text="Follow the operating system's light / dark setting",
                        variable=self.auto_mode_var, value="os", command=self._auto_toggled).grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(4, 0))
        ttk.Radiobutton(parent, text="Follow the time of day",
                        variable=self.auto_mode_var, value="time", command=self._auto_toggled).grid(
            row=3, column=0, columnspan=3, sticky="w")
        names = self._theme_names()
        ttk.Label(parent, text="Day theme (light)").grid(row=4, column=0, sticky="w", pady=(8, 2))
        light = ttk.Combobox(parent, textvariable=self.auto_light_var, values=names, state="readonly", width=26)
        light.grid(row=4, column=1, sticky="ew", padx=(8, 0), pady=(8, 2))
        light.bind("<<ComboboxSelected>>", lambda _e: self._auto_toggled())
        ttk.Label(parent, textvariable=self.auto_light_hint_var).grid(row=4, column=2, sticky="w", padx=(6, 0))
        ttk.Label(parent, text="Night theme (dark)").grid(row=5, column=0, sticky="w", pady=2)
        dark = ttk.Combobox(parent, textvariable=self.auto_dark_var, values=names, state="readonly", width=26)
        dark.grid(row=5, column=1, sticky="ew", padx=(8, 0), pady=2)
        dark.bind("<<ComboboxSelected>>", lambda _e: self._auto_toggled())
        ttk.Label(parent, textvariable=self.auto_dark_hint_var).grid(row=5, column=2, sticky="w", padx=(6, 0))

        times = ttk.Frame(parent)
        times.grid(row=6, column=0, columnspan=3, sticky="w", pady=(8, 2))
        ttk.Label(times, text="Day starts").pack(side="left")
        day = ttk.Entry(times, textvariable=self.auto_day_var, width=6)
        day.pack(side="left", padx=(6, 14))
        ttk.Label(times, text="Night starts").pack(side="left")
        night = ttk.Entry(times, textvariable=self.auto_night_var, width=6)
        night.pack(side="left", padx=(6, 0))
        for entry in (day, night):
            entry.bind("<FocusOut>", lambda _e: self._auto_time_changed())
            entry.bind("<Return>", lambda _e: self._auto_time_changed())
        note = ttk.Label(parent, justify="left", wraplength=410,
                         text="24-hour HH:MM. Used for 'time of day', and when the operating system setting can't be read.")
        note.grid(row=7, column=0, columnspan=3, sticky="w")
        buttons = ttk.Frame(parent)
        buttons.grid(row=8, column=0, columnspan=3, sticky="w", pady=(8, 2))
        ttk.Button(buttons, text="Preview day", command=lambda: self._choose_theme(self.auto_light_var.get())).pack(side="left")
        ttk.Button(buttons, text="Preview night", command=lambda: self._choose_theme(self.auto_dark_var.get())).pack(
            side="left", padx=(6, 0))
        ttk.Button(buttons, text="Apply now", command=self._auto_apply_now).pack(side="left", padx=(6, 0))
        status = ttk.Label(parent, textvariable=self.auto_status_var, justify="left", wraplength=410)
        status.grid(row=9, column=0, columnspan=3, sticky="w", pady=(6, 0))
        saved_note = ttk.Label(parent, justify="left", wraplength=410,
                               text="Saved with Apply / Save. While this window is open it re-checks every 30 seconds.")
        saved_note.grid(row=10, column=0, columnspan=3, sticky="w", pady=(4, 0))
        self._auto_wrap(parent, intro, note, status, saved_note)
        for var in (self.auto_enabled_var, self.auto_mode_var, self.auto_light_var, self.auto_dark_var,
                    self.auto_day_var, self.auto_night_var):
            var.trace_add("write", lambda *_: self._auto_vars_changed())
        self._auto_update_hints()
        self._auto_status()
        if self._auto_after is None:
            self._auto_after = self.after(2000, self._auto_tick)

    def _auto_vars_changed(self):
        if self._auto_loading:
            return
        self._auto_update_hints()
        self._auto_status()

    def _auto_toggled(self):
        """Enable / mode / theme changed: follow the new settings straight away."""
        if self._auto_loading:
            return
        self._auto_update_hints()
        self._auto_check(force=True)

    def _auto_time_changed(self):
        self._auto_check()

    def _auto_apply_now(self):
        state, _how = auto_theme_state(self._auto_settings(), now=self._auto_now)
        self._auto_apply(state)

    def _auto_apply(self, state):
        settings = self._auto_settings()
        theme = settings["dark" if state == "dark" else "light"]
        if not theme:
            return
        try:
            self._hover_stop()
            self._palette_override = None
            self.theme_var.set(theme)
            self.apply(save=True)
        except Exception:
            pass

    def _auto_check(self, force=False):
        settings = self._auto_settings()
        if not settings["enabled"]:
            self._auto_last_state = None
            self._auto_status()
            return
        state, _how = auto_theme_state(settings, now=self._auto_now)
        wanted = settings["dark" if state == "dark" else "light"]
        if force or state != self._auto_last_state:
            self._auto_last_state = state
            if force or wanted != self._saved_theme():
                self._auto_apply(state)
        self._auto_status()

    def _auto_tick(self):
        try:
            if not self.winfo_exists():
                return
            self._auto_check()
        except tk.TclError:
            return
        except Exception:
            pass
        try:
            self._auto_after = self.after(30000, self._auto_tick)
        except Exception:
            self._auto_after = None

    # ----------------------------------------------------------- contact sheet
    def _make_contact_sheet_all(self):
        self._make_contact_sheet(filter_text="")

    @staticmethod
    def _sheet_font(names, size):
        from PIL import ImageFont
        for name in names:
            try:
                return ImageFont.truetype(name, size)
            except Exception:
                continue
        return ImageFont.load_default()

    @staticmethod
    def _sheet_text_width(draw, text, font):
        try:
            return draw.textlength(text, font=font)
        except Exception:
            return len(text) * 7

    def _sheet_palette(self, palette):
        """Palette with every colour as #rrggbb (Pillow cannot read Tk names like firebrick4)."""
        out = {}
        for key, value in dict(palette).items():
            if isinstance(value, str):
                try:
                    r, g, b = (v // 257 for v in self.winfo_rgb(value))
                    value = f"#{r:02x}{g:02x}{b:02x}"
                except Exception:
                    pass
            out[key] = value
        return out

    def _draw_sheet_tile(self, draw, x, y, w, h, name, c, fonts, current):
        c = self._sheet_palette(c)
        even, odd = self._row_colours(c)
        fg = c.get("fg", "#111111")
        selected = c.get("selected", "#447aa6")
        selected_fg = c.get("selected_fg", "#ffffff")
        bar = c.get("panel", c.get("bg", "#dddddd"))
        head_fg = c.get("heading_fg", fg)
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=c.get("bg", "#ffffff"))
        draw.rectangle([x, y, x + w - 1, y + 31], fill=bar)
        number = self._theme_number(name)
        left = x + 8
        if isinstance(number, int):
            label = f"{number:03d}"
            width = self._sheet_text_width(draw, label, fonts["bold"])
            draw.rectangle([x + 4, y + 4, x + 12 + width, y + 27], fill=selected)
            draw.text((x + 8, y + 8), label, fill=selected_fg, font=fonts["bold"])
            left = x + 20 + width
        draw.text((left, y + 8), name, fill=head_fg, font=fonts["bold"])
        bx = x + w - 58
        draw.rectangle([bx, y + 6, x + w - 5, y + 25], fill=c.get("button_hover", bar), outline=c.get("border", fg))
        draw.text((bx + 9, y + 9), "Button", fill=c.get("button_fg", fg), font=fonts["small"])
        rows = (("Alpha Ready", even, fg), ("Beta Selected", selected, selected_fg),
                ("Gamma Complete", even, fg), ("Delta Waiting", odd, fg))
        ry = y + 38
        for text, fill, text_fill in rows:
            draw.rectangle([x + 8, ry, x + w - 9, ry + 17], fill=fill)
            draw.text((x + 14, ry + 2), text, fill=text_fill, font=fonts["text"])
            ry += 18
        draw.text((x + 8, y + h - 20), "label text / muted", fill=c.get("label_fg", fg), font=fonts["small"])
        muted_w = self._sheet_text_width(draw, "muted", fonts["small"])
        draw.text((x + w - 10 - muted_w, y + h - 20), "muted", fill=c.get("muted", fg), font=fonts["small"])
        if current:
            draw.rectangle([x, y, x + w - 1, y + h - 1], outline="#ffd400", width=3)

    def _make_contact_sheet(self, filter_text=None, open_after=True):
        """Render every theme (or those matching the filter) to one PNG."""
        if Image is None:
            messagebox.showerror("Contact sheet", "Pillow is required", parent=self.window)
            return None
        try:
            from PIL import ImageDraw
            words = self.theme_filter_var.get().strip() if filter_text is None else str(filter_text).strip()
            names = list(self._theme_names(words))
            if not names:
                self.quick_note_var.set("No themes match the filter - nothing to draw")
                return None
            cols, tile_w, tile_h, gap, margin, head = 5, 238, 136, 10, 14, 50
            rows = (len(names) + cols - 1) // cols
            width = margin * 2 + cols * tile_w + (cols - 1) * gap
            height = head + margin + rows * tile_h + (rows - 1) * gap
            sheet = Image.new("RGB", (width, height), "#808080")
            draw = ImageDraw.Draw(sheet)
            fonts = {
                "title": self._sheet_font(("segoeuib.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"), 16),
                "bold": self._sheet_font(("segoeuib.ttf", "DejaVuSans-Bold.ttf", "arialbd.ttf"), 13),
                "text": self._sheet_font(("segoeui.ttf", "DejaVuSans.ttf", "arial.ttf"), 12),
                "small": self._sheet_font(("segoeui.ttf", "DejaVuSans.ttf", "arial.ttf"), 11),
            }
            saved = self._saved_theme()
            scope = f"filter: {words}" if words else "all themes"
            draw.text((margin, 8), f"Theme contact sheet - {len(names)} themes ({scope})", fill="#ffffff", font=fonts["title"])
            draw.text((margin, 29),
                      f"{self.app_name}   |   saved theme: {self._theme_label(saved)} (gold outline)   |   "
                      f"{datetime.now():%Y-%m-%d %H:%M}",
                      fill="#ffffff", font=fonts["small"])
            for index, name in enumerate(names):
                row, col = divmod(index, cols)
                x = margin + col * (tile_w + gap)
                y = head + row * (tile_h + gap)
                palette = self._palette(name, use_override=False)
                self._draw_sheet_tile(draw, x, y, tile_w, tile_h, name, palette, fonts, name == saved)
            folder = self._screenshot_folder()
            folder.mkdir(parents=True, exist_ok=True)
            suffix = ("." + self._screenshot_slug(words)) if words else ""
            target = folder / f"{self._screenshot_prefix()}contact_sheet{suffix}.png"
            sheet.save(target, "PNG")
            self.quick_note_var.set(f"Contact sheet saved: {target.name} ({len(names)} themes)")
            try:
                self._screenshot_refresh(target.name)
            except Exception:
                pass
            if open_after:
                webbrowser.open(target.as_uri())
            return target
        except Exception as exc:
            messagebox.showerror("Contact sheet", str(exc), parent=self.window)
            return None

    # ------------------------------------------------ explorer / clipboard / attach
    @staticmethod
    def _reveal_in_file_manager(path):
        """Open the folder containing path, selecting the file where the OS supports it."""
        path = Path(path)
        try:
            if sys.platform.startswith("win"):
                if path.is_file():
                    subprocess.Popen(["explorer", "/select,", str(path)])
                else:
                    os.startfile(str(path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", "-R", str(path)] if path.is_file() else ["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path.parent if path.is_file() else path)])
            return True
        except Exception:
            return False

    def _screenshot_explorer(self):
        path = self._screenshot_selected()
        target = path if path is not None else self._screenshot_folder()
        if not self._reveal_in_file_manager(target):
            messagebox.showerror("Screenshots", f"Could not open {target}", parent=self.window)

    @staticmethod
    def _copy_image_to_clipboard(path):
        """Put the image itself on the OS clipboard.  Returns True on success."""
        path = str(path)
        try:
            if sys.platform.startswith("win"):
                quoted = path.replace("'", "''")
                script = (
                    "Add-Type -AssemblyName System.Windows.Forms,System.Drawing;"
                    f"$i=[System.Drawing.Image]::FromFile('{quoted}');"
                    "[System.Windows.Forms.Clipboard]::SetImage($i);$i.Dispose()"
                )
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
                done = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", script],
                                      capture_output=True, timeout=20, creationflags=flags)
                return done.returncode == 0
            if sys.platform == "darwin":
                script = f'set the clipboard to (read (POSIX file "{path}") as «class PNGf»)'
                return subprocess.run(["osascript", "-e", script], capture_output=True, timeout=20).returncode == 0
            for cmd in (["wl-copy", "--type", "image/png"], ["xclip", "-selection", "clipboard", "-t", "image/png", "-i"]):
                try:
                    with open(path, "rb") as handle:
                        if subprocess.run(cmd, stdin=handle, capture_output=True, timeout=20).returncode == 0:
                            return True
                except FileNotFoundError:
                    continue
        except Exception:
            pass
        return False

    def _screenshot_copy_image(self):
        path = self._screenshot_selected()
        if path is None:
            messagebox.showinfo("Screenshots", "Select a screenshot first", parent=self.window)
            return
        if self._copy_image_to_clipboard(path):
            self.screenshot_status_var.set(f"Copied {path.name} to the clipboard - paste it into your message")
            return
        try:
            self.window.clipboard_clear()
            self.window.clipboard_append(str(path))
        except Exception:
            pass
        self.screenshot_status_var.set("Could not copy the image itself; its file path was copied instead")

    # ------------------------------------------------------------ report data
    _SECRET_KEY = re.compile(r"pass|secret|token|key|credential|uri|auth", re.I)

    @classmethod
    def _redact(cls, value, key=""):
        if cls._SECRET_KEY.search(str(key)) and value not in (None, "", False, True):
            return "***redacted***"
        if isinstance(value, dict):
            return {str(k): cls._redact(v, k) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [cls._redact(v, key) for v in value]
        if isinstance(value, str):
            return re.sub(r"(://[^/\s:@]+:)[^@\s]+@", r"\1***@", value)
        return value

    @classmethod
    def _flatten(cls, value, prefix=""):
        out = {}
        if isinstance(value, dict):
            for k, v in value.items():
                out.update(cls._flatten(v, f"{prefix}.{k}" if prefix else str(k)))
        else:
            out[prefix] = json.dumps(value, default=str, ensure_ascii=False, sort_keys=True)
        return out

    def _last_report_path(self):
        return self._screenshot_folder() / f"{self._screenshot_prefix()}report.last.json"

    def _config_changes(self, config):
        """Settings that differ from the built-in defaults and from the previous saved report."""
        defaults = {
            "ui_theme_name": self._default_theme(),
            "ui_density": self._default_density(),
            "language": "en",
        }
        vs_defaults = []
        for key, default in defaults.items():
            now = config.get(key)
            if now not in (None, "", default):
                vs_defaults.append((key, str(default), str(now)))
        since = []
        last_time = ""
        try:
            previous = json.loads(self._last_report_path().read_text(encoding="utf-8"))
            last_time = str(previous.get("generated", ""))
            old, new = previous.get("flat", {}), self._flatten(config)
            for key in sorted(set(old) | set(new)):
                if old.get(key) != new.get(key):
                    since.append((key, old.get(key, "(not set)"), new.get(key, "(removed)")))
        except Exception:
            pass
        return {"defaults": vs_defaults, "since_last": since, "last_time": last_time}

    def _report_data(self):
        """Gather identity, version, config, changes and table checks into one structure."""
        text, summary = self._identity_value()
        identity = []
        for line in text.splitlines():
            label, sep, rest = line.partition(": ")
            identity.append((label, rest) if sep else ("", line))
        snapshot = dict(self.config)
        try:
            self.capture_into_config()
        except Exception:
            pass
        config = self._redact(dict(self.config))
        self.config.clear()
        self.config.update(snapshot)
        try:
            tk_version = str(self.tk.call("info", "patchlevel"))
            screen = f"{self.winfo_screenwidth()}x{self.winfo_screenheight()} @ scaling {float(self.tk.call('tk', 'scaling')):.2f}"
        except Exception:
            tk_version, screen = "", ""
        stripes = self._stripe_problems()
        if stripes is None:
            stripe_lines = ["Not checked (cpc_treeviews not available)"]
        elif not stripes:
            stripe_lines = ["OK - every table's odd/even colours match the applied theme"]
        else:
            stripe_lines = [f"{p[0]}: expected {p[1]}, found {p[2]}" for p in stripes]
        problem = ""
        if hasattr(self, "report_problem_text"):
            problem = self.report_problem_text.get("1.0", "end").strip()
        return {
            "title": str(self.window_title_var.get() or self.app_name),
            "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "summary": summary,
            "problem": problem,
            "identity": identity,
            "config": config,
            "changes": self._config_changes(config),
            "stripes": stripe_lines,
            "system": {
                "OS": platform.platform(), "Machine": platform.machine(),
                "Python": platform.python_version(), "Tk": tk_version,
                "Screen": screen, "UI Choices": f"v{version}",
                "Global config": "{source}: {path}".format(**{k: global_config_status().get(k, "") for k in ("source", "path")}),
                "Saved theme": self._theme_label(self._saved_theme()),
            },
        }

    def _report_plain_text(self, data=None):
        data = data or self._report_data()
        lines = [f"{data['title']} - report generated {data['generated']}", f"Version: {data['summary']}", ""]
        if data["problem"]:
            lines += ["PROBLEM", data["problem"], ""]
        lines += ["IDENTITY"] + [f"  {k}: {v}" if k else f"  {v}" for k, v in data["identity"]]
        lines += ["", "SYSTEM"] + [f"  {k}: {v}" for k, v in data["system"].items()]
        ch = data["changes"]
        lines += ["", "CHANGED FROM DEFAULTS"] + ([f"  {k}: {a} -> {b}" for k, a, b in ch["defaults"]] or ["  (none)"])
        lines += ["", f"CHANGED SINCE LAST REPORT ({ch['last_time'] or 'no previous report'})"]
        lines += [f"  {k}: {a} -> {b}" for k, a, b in ch["since_last"]] or ["  (none)"]
        lines += ["", "TABLE STRIPES"] + [f"  {s}" for s in data["stripes"]]
        lines += ["", "CONFIG", json.dumps(data["config"], indent=2, default=str, ensure_ascii=False)]
        return "\n".join(lines)

    def _report_html(self, data=None, screenshot=None):
        """One self-contained HTML page (inline CSS, optional embedded screenshot)."""
        data = data or self._report_data()
        esc = html_lib.escape

        def table(pairs, header=None):
            head = f"<tr>{''.join(f'<th>{esc(h)}</th>' for h in header)}</tr>" if header else ""
            body = "".join("<tr>" + "".join(f"<td>{esc(str(c))}</td>" for c in row) + "</tr>" for row in pairs)
            return f"<table>{head}{body}</table>"

        rows = "".join(
            f"<tr><th>{esc(k)}</th><td>{esc(v)}</td></tr>" if k else f"<tr><td colspan=2>{esc(v)}</td></tr>"
            for k, v in data["identity"]
        )
        sysrows = "".join(f"<tr><th>{esc(k)}</th><td>{esc(str(v))}</td></tr>" for k, v in data["system"].items())
        ch = data["changes"]
        defaults_html = table(ch["defaults"], ("Setting", "Default", "Now")) if ch["defaults"] else "<p class=m>None</p>"
        since_html = table(ch["since_last"], ("Setting", "Before", "Now")) if ch["since_last"] else "<p class=m>None</p>"
        stripes_html = "<ul>" + "".join(f"<li>{esc(s)}</li>" for s in data["stripes"]) + "</ul>"
        problem_html = (f"<h2>Problem</h2><p class=problem>{esc(data['problem'])}</p>") if data["problem"] else ""
        cfg = esc(json.dumps(data["config"], indent=2, default=str, ensure_ascii=False))
        shot = ""
        if screenshot is not None and Image is not None:
            try:
                with Image.open(screenshot) as img:
                    img = img.convert("RGB")
                    img.thumbnail((1600, 1600))
                    buf = io.BytesIO()
                    img.save(buf, "PNG", optimize=True)
                b64 = base64.b64encode(buf.getvalue()).decode("ascii")
                shot = (f"<h2>Screenshot</h2><p class=m>{esc(Path(screenshot).name)}</p>"
                        f"<img alt='screenshot' src='data:image/png;base64,{b64}'>")
            except Exception as exc:
                shot = f"<h2>Screenshot</h2><p class=m>Could not embed: {esc(str(exc))}</p>"
        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(data['title'])} - report</title>
<style>
:root {{ --bg:#fff; --fg:#1b1f24; --muted:#5f6870; --line:#d5dbe1; --head:#eef2f6; --accent:#1f5fe0; }}
@media (prefers-color-scheme: dark) {{ :root {{ --bg:#16191d; --fg:#e6e9ed; --muted:#99a2ac; --line:#323941; --head:#1f242a; --accent:#7aa7ff; }} }}
body {{ margin:0; padding:24px; background:var(--bg); color:var(--fg); font:14px/1.45 system-ui,Segoe UI,Arial,sans-serif; }}
main {{ max-width:960px; margin:0 auto; }}
h1 {{ margin:0 0 2px; font-size:22px; }} h2 {{ margin:22px 0 6px; font-size:15px; color:var(--accent); }}
.m {{ color:var(--muted); margin:0 0 8px; }}
.problem {{ white-space:pre-wrap; padding:10px; border:1px solid var(--line); background:var(--head); margin:0; }}
table {{ border-collapse:collapse; width:100%; }}
th,td {{ text-align:left; vertical-align:top; padding:4px 8px; border:1px solid var(--line); word-break:break-all; }}
th {{ background:var(--head); font-weight:600; }}
table.kv th {{ width:200px; }}
pre {{ margin:0; padding:10px; background:var(--head); border:1px solid var(--line); overflow:auto; font:12px/1.4 Consolas,monospace; }}
img {{ max-width:100%; border:1px solid var(--line); }}
@media print {{ body {{ padding:0; }} h2 {{ break-after:avoid; }} }}
</style></head><body><main>
<h1>{esc(data['title'])}</h1>
<p class="m">Report generated {esc(data['generated'])} &middot; {esc(data['summary'])}</p>
{problem_html}
<h2>Application identity / version trace</h2><table class="kv">{rows}</table>
<h2>System</h2><table class="kv">{sysrows}</table>
<h2>Changed from defaults</h2>{defaults_html}
<h2>Changed since last report ({esc(ch['last_time'] or 'no previous report')})</h2>{since_html}
<h2>Table stripes (odd / even)</h2>{stripes_html}
<h2>Configuration</h2><pre>{cfg}</pre>
{shot}
</main></body></html>
"""

    # --------------------------------------------------------- attach to image
    def _screenshot_attach_info(self):
        """Save a copy of the selected screenshot with identity/config attached.

        The copy gets a text banner under the picture (readable by anyone) and the
        full report JSON embedded in the PNG metadata.  The original is untouched.
        """
        path = self._screenshot_selected()
        if path is None:
            messagebox.showinfo("Screenshots", "Select a screenshot first", parent=self.window)
            return
        if Image is None:
            messagebox.showerror("Screenshots", "Pillow is required", parent=self.window)
            return
        try:
            from PIL import ImageDraw, ImageFont, PngImagePlugin
            data = self._report_data()
            banner = [f"{data['title']}   |   {data['generated']}   |   Version: {data['summary']}"]
            wanted = ("File name", "Running file", "Config file", "Config modified", "PC", "User",
                      "Python", "Common UI Choices")
            banner += [f"{k}: {v}" for k, v in data["identity"] if k in wanted]
            cfg = self.config
            banner.append("Theme: %s | Density: %s | Window: %sx%s" % (
                cfg.get("ui_theme_name", ""), cfg.get("ui_density", ""),
                cfg.get("window_width", ""), cfg.get("window_height", "")))
            if data["problem"]:
                banner.append("Problem: " + data["problem"].replace("\n", " "))
            with Image.open(path) as opened:
                shot = opened.convert("RGB")
            font = None
            for name in ("consola.ttf", "DejaVuSansMono.ttf", "arial.ttf"):
                try:
                    font = ImageFont.truetype(name, 13)
                    break
                except Exception:
                    continue
            font = font or ImageFont.load_default()
            line_h, pad = 18, 10
            max_chars = max(40, (shot.width - 2 * pad) // 7)
            lines = [ln if len(ln) <= max_chars else ln[:max_chars - 3] + "..." for ln in banner]
            canvas = Image.new("RGB", (shot.width, shot.height + 2 * pad + line_h * len(lines)), "#f3f5f7")
            canvas.paste(shot, (0, 0))
            draw = ImageDraw.Draw(canvas)
            draw.line([(0, shot.height), (shot.width, shot.height)], fill="#9aa5b1", width=2)
            y = shot.height + pad
            for ln in lines:
                draw.text((pad, y), ln, fill="#1b1f24", font=font)
                y += line_h
            meta = PngImagePlugin.PngInfo()
            meta.add_text("ui_choices_report", json.dumps(data, default=str, ensure_ascii=False))
            target = path.with_name(path.stem + "_info.png")
            n = 2
            while target.exists():
                target = path.with_name(f"{path.stem}_info{n}.png")
                n += 1
            canvas.save(target, "PNG", pnginfo=meta)
            self._screenshot_refresh(target.name)
            self.screenshot_status_var.set(f"Saved {target.name} (config attached). Use Copy image or Open in Explorer to send it.")
        except Exception as exc:
            messagebox.showerror("Attach info", str(exc), parent=self.window)

    # -------------------------------------------------------------- report tab
    def _build_report_tab(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(3, weight=1)
        ttk.Label(parent, text="Report", font=("TkDefaultFont", 12, "bold")).grid(row=0, column=0, sticky="w", padx=12, pady=(12, 2))
        self.report_include_shot_var = tk.BooleanVar(master=self, value=False)
        self.report_status_var = tk.StringVar(master=self, value="")
        bar = ttk.Frame(parent)
        bar.grid(row=1, column=0, sticky="ew", padx=12, pady=(4, 6))
        ttk.Button(bar, text="Refresh", command=self._report_refresh).pack(side="left")
        ttk.Button(bar, text="Save HTML", command=lambda: self._report_save(False)).pack(side="left", padx=6)
        ttk.Button(bar, text="Save + open", command=lambda: self._report_save(True)).pack(side="left")
        ttk.Button(bar, text="Save zip bundle", command=self._report_bundle).pack(side="left", padx=6)
        ttk.Button(bar, text="Copy text", command=self._report_copy).pack(side="left")
        ttk.Checkbutton(bar, text="Include selected screenshot",
                        variable=self.report_include_shot_var).pack(side="left", padx=(10, 0))
        prob = ttk.Frame(parent)
        prob.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 6))
        prob.columnconfigure(1, weight=1)
        ttk.Label(prob, text="What went wrong?").grid(row=0, column=0, sticky="nw", padx=(0, 8))
        self.report_problem_text = tk.Text(prob, height=3, wrap="word", undo=True)
        self.report_problem_text.grid(row=0, column=1, sticky="ew")
        frame = ttk.Frame(parent)
        frame.grid(row=3, column=0, sticky="nsew", padx=12, pady=(0, 4))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        self.report_text = tk.Text(frame, wrap="none", height=12, undo=False)
        self.report_text.grid(row=0, column=0, sticky="nsew")
        ys = ttk.Scrollbar(frame, orient="vertical", command=self.report_text.yview)
        ys.grid(row=0, column=1, sticky="ns")
        xs = ttk.Scrollbar(frame, orient="horizontal", command=self.report_text.xview)
        xs.grid(row=1, column=0, sticky="ew")
        self.report_text.configure(yscrollcommand=ys.set, xscrollcommand=xs.set, state="disabled")
        ttk.Label(parent, textvariable=self.report_status_var, wraplength=1000, justify="left").grid(
            row=4, column=0, sticky="w", padx=12, pady=(0, 10))
        parent.bind("<Map>", lambda _e: self._report_refresh(), add="+")

    def _report_refresh(self):
        try:
            text = self._report_plain_text()
        except Exception as exc:
            text = f"Could not build report: {exc}"
        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", text)
        self.report_text.configure(state="disabled")

    def _report_copy(self):
        try:
            self.window.clipboard_clear()
            self.window.clipboard_append(self._report_plain_text())
            self.report_status_var.set("Report text copied to clipboard")
        except Exception as exc:
            self.report_status_var.set(f"Copy failed: {exc}")

    def _report_selected_shot(self):
        if not self.report_include_shot_var.get():
            return None
        shot = self._screenshot_selected()
        if shot is None:
            self.report_status_var.set("No screenshot selected - saved without one")
        return shot

    def _remember_report(self, data):
        """Store this report's config so the next report can show what changed."""
        try:
            snapshot = {"generated": data["generated"], "flat": self._flatten(data["config"])}
            self._last_report_path().write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def _report_save(self, open_after):
        try:
            data = self._report_data()
            shot = self._report_selected_shot()
            folder = self._screenshot_folder()
            folder.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target = folder / f"{self._screenshot_prefix()}report.{stamp}.html"
            target.write_text(self._report_html(data, screenshot=shot), encoding="utf-8")
            self._remember_report(data)
            self.report_status_var.set(f"Saved {target}")
            if open_after:
                webbrowser.open(target.as_uri())
            else:
                self._reveal_in_file_manager(target)
        except Exception as exc:
            self.report_status_var.set(f"Report failed: {exc}")
            messagebox.showerror("Report", str(exc), parent=self.window)

    def _report_bundle(self):
        """One zip to send: HTML report, raw JSON, text, and the selected screenshot."""
        try:
            data = self._report_data()
            shot = self._report_selected_shot()
            folder = self._screenshot_folder()
            folder.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target = folder / f"{self._screenshot_prefix()}bundle.{stamp}.zip"
            with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as bundle:
                bundle.writestr("report.html", self._report_html(data))
                bundle.writestr("report.json", json.dumps(data, indent=2, default=str, ensure_ascii=False))
                bundle.writestr("report.txt", self._report_plain_text(data))
                if shot is not None:
                    bundle.write(shot, shot.name)
            self._remember_report(data)
            self.report_status_var.set(f"Saved {target}")
            self._reveal_in_file_manager(target)
        except Exception as exc:
            self.report_status_var.set(f"Bundle failed: {exc}")
            messagebox.showerror("Report", str(exc), parent=self.window)

    def _build_expert_tab(self, parent):
        """Finer per-application appearance controls for experienced users."""
        body = ttk.Panedwindow(parent, orient="horizontal")
        body.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)
        left = ttk.Frame(body)
        right = ttk.Frame(body)
        body.add(left, weight=3)
        body.add(right, weight=4)
        left.columnconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=1)

        box = ttk.LabelFrame(left, text="Expert Appearance — saved for this application", padding=12)
        box.grid(row=0, column=0, sticky="ew")
        box.columnconfigure(1, weight=1)

        ttk.Label(box, text="Theme").grid(row=0, column=0, sticky="w", pady=5)
        self.expert_theme_combo = ttk.Combobox(
            box, textvariable=self.theme_var, values=self._theme_names(), state="readonly", width=30
        )
        self.expert_theme_combo.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=5)
        self.expert_theme_combo.bind("<<ComboboxSelected>>", self._on_theme_selected)

        ttk.Label(box, text="Density").grid(row=1, column=0, sticky="w", pady=5)
        self.expert_density_combo = ttk.Combobox(
            box, textvariable=self.density_var, values=self._density_names(), state="readonly", width=30
        )
        self.expert_density_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=5)
        self.expert_density_combo.bind("<<ComboboxSelected>>", lambda _e: self.update_preview())

        font_names = self._font_families()
        rows = (
            ("Interface font", self.interface_font_var, "Buttons, tabs, labels and normal controls"),
            ("Reading font", self.reading_font_var, "Lyrics, introductions, dictionaries and long reading text"),
            ("Monospace font", self.monospace_font_var, "Logs, JSON, code and technical/status text"),
        )
        row = 2
        for label, variable, help_text in rows:
            ttk.Label(box, text=label).grid(row=row, column=0, sticky="w", pady=5)
            combo = ttk.Combobox(box, textvariable=variable, values=font_names, state="readonly", width=30)
            combo.grid(row=row, column=1, sticky="ew", padx=(8, 0), pady=5)
            combo.bind("<<ComboboxSelected>>", lambda _e: self.update_expert_preview())
            row += 1
            ttk.Label(box, text=help_text, justify="left", wraplength=390).grid(
                row=row, column=0, columnspan=2, sticky="w", pady=(0, 4)
            )
            row += 1

        ttk.Label(box, text="Font size").grid(row=row, column=0, sticky="w", pady=5)
        size_values = tuple(str(v) for v in (70, 80, 90, 100, 110, 125, 140, 160, 180, 200))
        self.expert_font_size_combo = ttk.Combobox(
            box, textvariable=self.font_size_percent_var, values=size_values, state="readonly", width=12
        )
        self.expert_font_size_combo.grid(row=row, column=1, sticky="w", padx=(8, 0), pady=5)
        self.expert_font_size_combo.bind("<<ComboboxSelected>>", lambda _e: self.update_expert_preview())
        ttk.Label(box, text="Percentage scales type only; density remains independent.").grid(
            row=row + 1, column=0, columnspan=2, sticky="w", pady=(0, 8)
        )

        ttk.Separator(box, orient="horizontal").grid(row=row + 2, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Label(
            box,
            text=(
                "Standard is the simple user surface. Expert Appearance stores finer typography and spacing "
                "for this application while preserving the same Theme and Density choices."
            ),
            justify="left",
            wraplength=430,
        ).grid(row=row + 3, column=0, columnspan=2, sticky="w")

        self._build_expert_sample(right)

    def _build_expert_sample(self, parent):
        sample_box = ttk.LabelFrame(parent, text="Expert live sample — preview only until Apply", padding=12)
        sample_box.grid(row=0, column=0, sticky="nsew")
        sample_box.columnconfigure(0, weight=1)
        sample_box.rowconfigure(1, weight=1)

        ttk.Label(
            sample_box,
            text="Theme, density and fonts update this sample immediately. Apply commits them to this application.",
            justify="left",
            wraplength=620,
        ).grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.expert_sample_surface = ttk.Frame(sample_box, style="UIChoicesExpert.TFrame", padding=14)
        self.expert_sample_surface.grid(row=1, column=0, sticky="nsew")
        self.expert_sample_surface.columnconfigure(0, weight=1)
        self.expert_sample_surface.rowconfigure(5, weight=1, minsize=130)

        ttk.Label(
            self.expert_sample_surface,
            text=f"{self.app_name} — expert sample controls",
            style="UIChoicesExpert.Title.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))
        ttk.Label(
            self.expert_sample_surface,
            text="Reading text: The same application can be dense without forcing smaller text.",
            style="UIChoicesExpert.Reading.TLabel",
            wraplength=600,
        ).grid(row=1, column=0, sticky="ew", pady=(0, 8))

        form = ttk.Frame(self.expert_sample_surface, style="UIChoicesExpert.TFrame")
        form.grid(row=2, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)
        ttk.Label(form, text="Name", style="UIChoicesExpert.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.expert_sample_entry = ttk.Entry(form, style="UIChoicesExpert.TEntry")
        self.expert_sample_entry.insert(0, "Sample text")
        self.expert_sample_entry.grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Choice", style="UIChoicesExpert.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.expert_sample_combo = ttk.Combobox(
            form, values=("Option One", "Option Two", "Option Three"), state="readonly", style="UIChoicesExpert.TCombobox"
        )
        self.expert_sample_combo.set("Option Two")
        self.expert_sample_combo.grid(row=1, column=1, sticky="ew", pady=4)

        actions = ttk.Frame(self.expert_sample_surface, style="UIChoicesExpert.TFrame")
        actions.grid(row=3, column=0, sticky="ew", pady=(8, 7))
        ttk.Button(actions, text="Primary", style="UIChoicesExpert.TButton").pack(side="left")
        ttk.Button(actions, text="Another Button", style="UIChoicesExpert.TButton").pack(side="left", padx=(8, 0))
        self.expert_sample_check_var = tk.BooleanVar(master=self, value=True)
        ttk.Checkbutton(
            actions, text="Example option", variable=self.expert_sample_check_var, style="UIChoicesExpert.TCheckbutton"
        ).pack(side="left", padx=(14, 0))

        sample_notebook = ttk.Notebook(self.expert_sample_surface, style="UIChoicesExpert.TNotebook")
        sample_notebook.grid(row=4, column=0, sticky="ew", pady=(2, 9))
        for label in ("Current", "Another Tab", "Details"):
            f = ttk.Frame(sample_notebook, style="UIChoicesExpert.TFrame", height=30)
            sample_notebook.add(f, text=label)

        table_host = ttk.Frame(self.expert_sample_surface, style="UIChoicesExpert.TFrame")
        table_host.grid(row=5, column=0, sticky="nsew")
        table_host.columnconfigure(0, weight=1)
        table_host.rowconfigure(0, weight=1)
        self.expert_sample_tree = ttk.Treeview(
            table_host, columns=("name", "status", "detail"), show="headings", height=6, style="UIChoicesExpert.Treeview"
        )
        self.expert_sample_tree.heading("name", text="Name")
        self.expert_sample_tree.heading("status", text="Status")
        self.expert_sample_tree.heading("detail", text="Detail")
        self.expert_sample_tree.column("name", width=150, anchor="w")
        self.expert_sample_tree.column("status", width=110, anchor="w")
        self.expert_sample_tree.column("detail", width=230, anchor="w")
        for index, values in enumerate((
            ("Alpha", "Ready", "Even row"),
            ("Beta", "Working", "Selected row sample"),
            ("Gamma", "Complete", "Even row, independent of density"),
            ("Delta", "Waiting", "Odd row, per application"),
            ("Epsilon", "Ready", "Even row"),
            ("Zeta", "Waiting", "Odd row"),
        )):
            self.expert_sample_tree.insert(
                "", "end", values=values,
                tags=("evenrow" if index % 2 == 0 else "oddrow",),
            )
        rows = self.expert_sample_tree.get_children()
        if len(rows) > 1:
            self.expert_sample_tree.selection_set(rows[1])
        self.expert_sample_tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table_host, orient="vertical", command=self.expert_sample_tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.expert_sample_tree.configure(yscrollcommand=scroll.set)

        self.expert_mono_label = ttk.Label(
            self.expert_sample_surface,
            text='Technical sample: {"status": "ready", "count": 4}',
            style="UIChoicesExpert.Mono.TLabel",
        )
        self.expert_mono_label.grid(row=6, column=0, sticky="w", pady=(9, 0))

    def _font_families(self):
        try:
            values = tuple(sorted(set(tkfont.families(self.window)), key=str.casefold))
        except Exception:
            values = ()
        current = (
            str(self.interface_font_var.get() or ""),
            str(self.reading_font_var.get() or ""),
            str(self.monospace_font_var.get() or ""),
        )
        preferred = ("Segoe UI", "Arial", "Verdana", "Georgia", "Atkinson Hyperlegible", "Noto Sans", "Consolas", "Courier New")
        merged = []
        for name in current + preferred + values:
            if name and name not in merged:
                merged.append(name)
        return tuple(merged)

    def _appearance_values(self):
        try:
            size_percent = int(self.font_size_percent_var.get())
        except (TypeError, ValueError):
            size_percent = 100
        size_percent = min(200, max(70, size_percent))
        self.font_size_percent_var.set(str(size_percent))
        return {
            "theme": self._normalize_theme(self.theme_var.get()),
            "density": self._normalize_density(self.density_var.get()),
            "interface_font": str(self.interface_font_var.get() or "Segoe UI").strip() or "Segoe UI",
            "reading_font": str(self.reading_font_var.get() or "Segoe UI").strip() or "Segoe UI",
            "monospace_font": str(self.monospace_font_var.get() or "Consolas").strip() or "Consolas",
            "font_size_percent": size_percent,
        }

    def update_expert_preview(self):
        if not hasattr(self, "expert_sample_surface"):
            return
        appearance = self._appearance_values()
        palette = self._palette(appearance["theme"])
        density = self._density_palette(appearance["density"])
        self._configure_expert_preview_styles(palette, density, appearance)

    def _configure_expert_preview_styles(self, c, d, appearance):
        style = ttk.Style(self.window)
        scale = appearance["font_size_percent"] / 100.0
        interface_size = max(7, round(10 * scale))
        title_size = max(9, round(12 * scale))
        reading_size = max(7, round(10 * scale))
        mono_size = max(7, round(9 * scale))
        interface_font = (appearance["interface_font"], interface_size)
        reading_font = (appearance["reading_font"], reading_size)
        mono_font = (appearance["monospace_font"], mono_size)

        style.configure("UIChoicesExpert.TFrame", background=c["bg"])
        style.configure("UIChoicesExpert.TLabel", background=c["bg"], foreground=c["fg"], font=interface_font)
        style.configure("UIChoicesExpert.Title.TLabel", background=c["bg"], foreground=c["fg"], font=(appearance["interface_font"], title_size, "bold"))
        style.configure("UIChoicesExpert.Reading.TLabel", background=c["bg"], foreground=c["fg"], font=reading_font)
        style.configure("UIChoicesExpert.Mono.TLabel", background=c["bg"], foreground=c["muted"], font=mono_font)
        style.configure("UIChoicesExpert.TButton", background=c["panel"], foreground=c["fg"], padding=d["button_padding"], relief="flat", font=interface_font)
        style.map("UIChoicesExpert.TButton", background=[("pressed", c["button_pressed"]), ("active", c["button_hover"])])
        style.configure("UIChoicesExpert.TEntry", fieldbackground=c["field"], foreground=c["fg"], insertcolor=c["fg"], padding=d["entry_padding"], font=interface_font)
        style.configure("UIChoicesExpert.TCombobox", fieldbackground=c["field"], background=c["panel"], foreground=c["fg"], selectbackground=c["selected"], selectforeground=c["selected_fg"], arrowcolor=c["fg"], font=interface_font)
        style.map("UIChoicesExpert.TCombobox", fieldbackground=[("readonly", c["field"])], foreground=[("readonly", c["fg"])], background=[("readonly", c["panel"]), ("active", c["button_hover"])])
        style.configure("UIChoicesExpert.TCheckbutton", background=c["bg"], foreground=c["fg"], font=interface_font)
        style.configure("UIChoicesExpert.TNotebook", background=c["bg"], borderwidth=0)
        style.configure("UIChoicesExpert.TNotebook.Tab", background=c["panel"], foreground=c["fg"], padding=d["tab_padding"], borderwidth=0, font=interface_font)
        style.map("UIChoicesExpert.TNotebook.Tab", background=[("selected", c["selected"]), ("active", c["button_hover"])], foreground=[("selected", c["selected_fg"]), ("active", c["fg"])], padding=[("selected", d["selected_tab_padding"]), ("!selected", d["tab_padding"])])
        style.configure("UIChoicesExpert.Treeview", background=c["field"], fieldbackground=c["field"], foreground=c["fg"], rowheight=max(d["tree_rowheight"], round(interface_size * 2.2)), borderwidth=0, font=interface_font)
        style.configure("UIChoicesExpert.Treeview.Heading", background=c["panel"], foreground=c["fg"], padding=d["tree_heading_padding"], borderwidth=0, font=(appearance["interface_font"], interface_size, "bold"))
        style.map("UIChoicesExpert.Treeview", background=[("selected", c["selected"])], foreground=[("selected", c["selected_fg"])])
        self._configure_row_tags(getattr(self, "expert_sample_tree", None), c)

    def _build_settings(self, parent):
        appearance = ttk.LabelFrame(parent, text="Appearance", padding=12)
        appearance.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        appearance.columnconfigure(1, weight=1)

        self._build_theme_tabs(appearance)
        ttk.Label(
            appearance,
            text="Controls background, panels, fields, selection colours, buttons and text contrast.",
            justify="left",
            wraplength=430,
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(0, 8))

        swatches = ttk.Frame(appearance)
        swatches.grid(row=4, column=0, columnspan=2, sticky="ew")
        # "Text" must stay last: _update_swatches draws its contrast dot on the last canvas.
        labels = ("Background", "Panel", "Field", "Selection", "Even row", "Odd row", "Text")
        per_line = 4
        for index, label in enumerate(labels):
            row, col = divmod(index, per_line)
            swatches.columnconfigure(col, weight=1, uniform="swatch")
            holder = ttk.Frame(swatches)
            holder.grid(
                row=row, column=col, sticky="ew",
                padx=(0 if col == 0 else 4, 0), pady=(0 if row == 0 else 6, 0),
            )
            canvas = tk.Canvas(holder, height=28, width=62, highlightthickness=1, bd=0)
            canvas.pack(fill="x")
            ttk.Label(holder, text=label, anchor="center").pack(fill="x", pady=(2, 0))
            self._swatch_canvases.append(canvas)

        ttk.Label(appearance, textvariable=self.palette_summary_var, justify="left", wraplength=430).grid(
            row=5, column=0, columnspan=2, sticky="w", pady=(8, 0)
        )

        ttk.Separator(appearance, orient="horizontal").grid(row=6, column=0, columnspan=2, sticky="ew", pady=10)

        ttk.Label(appearance, text="Density").grid(row=7, column=0, sticky="w", pady=5)
        self.density_combo = ttk.Combobox(
            appearance,
            textvariable=self.density_var,
            values=self._density_names(),
            state="readonly",
            width=30,
        )
        self.density_combo.grid(row=7, column=1, sticky="ew", padx=(8, 0), pady=5)
        self.density_combo.bind("<<ComboboxSelected>>", lambda _e: self.update_preview())
        ttk.Label(
            appearance,
            text=(
                "Compact fits more information on screen. Normal is the standard spacing. Spacious increases "
                "button padding, tab padding and list row height. Density never changes application data."
            ),
            justify="left",
            wraplength=430,
        ).grid(row=8, column=0, columnspan=2, sticky="w")

        window_box = ttk.LabelFrame(parent, text="Window & remembered position", padding=12)
        window_box.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        window_box.columnconfigure(1, weight=1)
        window_box.columnconfigure(3, weight=1)

        ttk.Label(window_box, text="Saved width").grid(row=0, column=0, sticky="w", pady=4)
        ttk.Entry(window_box, textvariable=self.window_width_var, width=10).grid(row=0, column=1, sticky="w", padx=(7, 14))
        ttk.Label(window_box, text="Saved height").grid(row=0, column=2, sticky="w", pady=4)
        ttk.Entry(window_box, textvariable=self.window_height_var, width=10).grid(row=0, column=3, sticky="w", padx=(7, 0))
        ttk.Button(window_box, text="Use Current Size", command=self.capture_current_size).grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(7, 2)
        )
        ttk.Label(window_box, textvariable=self.current_size_var).grid(row=1, column=2, columnspan=2, sticky="w", padx=(8, 0))
        ttk.Label(window_box, textvariable=self.mode_var, justify="left", wraplength=430).grid(
            row=2, column=0, columnspan=4, sticky="w", pady=(8, 0)
        )

        state_box = ttk.LabelFrame(parent, text="Remembered standard state", padding=12)
        state_box.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(state_box, textvariable=self.state_summary_var, justify="left", wraplength=430).pack(anchor="w")

        guide = ttk.LabelFrame(parent, text="What belongs here?", padding=12)
        guide.grid(row=3, column=0, sticky="ew")
        ttk.Label(
            guide,
            text=(
                "UI Choices is common across applications: theme, density, window size and standard remembered "
                "interface state.\n\nConfig is deliberately different in each application: databases, folders, "
                "file formats, service URLs, generation rules and other app-specific actions belong there."
            ),
            justify="left",
            wraplength=430,
        ).pack(anchor="w")

    def _build_sample(self, parent):
        sample_box = ttk.LabelFrame(parent, text="Live sample — preview only until Apply", padding=12)
        sample_box.grid(row=0, column=0, sticky="nsew")
        sample_box.columnconfigure(0, weight=1)
        sample_box.rowconfigure(1, weight=1)

        ttk.Label(
            sample_box,
            text=(
                "Change Theme or Density on the left.  This sample updates immediately without changing the rest "
                "of the application.  Apply commits the choice to the application."
            ),
            justify="left",
            wraplength=620,
        ).grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.sample_surface = ttk.Frame(sample_box, style="UIChoicesSample.TFrame", padding=14)
        self.sample_surface.grid(row=1, column=0, sticky="nsew")
        self.sample_surface.columnconfigure(0, weight=1)
        self.sample_surface.rowconfigure(4, weight=1, minsize=130)

        ttk.Label(
            self.sample_surface,
            text=f"{self.app_name} — sample controls",
            style="UIChoicesSample.Title.TLabel",
        ).grid(row=0, column=0, sticky="w", pady=(0, 10))

        form = ttk.Frame(self.sample_surface, style="UIChoicesSample.TFrame")
        form.grid(row=1, column=0, sticky="ew")
        form.columnconfigure(1, weight=1)
        ttk.Label(form, text="Name", style="UIChoicesSample.TLabel").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=4)
        self.sample_entry = ttk.Entry(form, style="UIChoicesSample.TEntry")
        self.sample_entry.insert(0, "Sample text")
        self.sample_entry.grid(row=0, column=1, sticky="ew", pady=4)
        ttk.Label(form, text="Choice", style="UIChoicesSample.TLabel").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=4)
        self.sample_combo = ttk.Combobox(
            form,
            values=("Option One", "Option Two", "Option Three"),
            state="readonly",
            style="UIChoicesSample.TCombobox",
        )
        self.sample_combo.set("Option Two")
        self.sample_combo.grid(row=1, column=1, sticky="ew", pady=4)

        actions = ttk.Frame(self.sample_surface, style="UIChoicesSample.TFrame")
        actions.grid(row=2, column=0, sticky="ew", pady=(8, 7))
        ttk.Button(actions, text="Primary", style="UIChoicesSample.TButton").pack(side="left")
        ttk.Button(actions, text="Another Button", style="UIChoicesSample.TButton").pack(side="left", padx=(8, 0))
        self.sample_check_var = tk.BooleanVar(master=self, value=True)
        ttk.Checkbutton(
            actions,
            text="Example option",
            variable=self.sample_check_var,
            style="UIChoicesSample.TCheckbutton",
        ).pack(side="left", padx=(14, 0))

        sample_notebook = ttk.Notebook(self.sample_surface, style="UIChoicesSample.TNotebook")
        sample_notebook.grid(row=3, column=0, sticky="ew", pady=(2, 9))
        for label in ("Current", "Another Tab", "Details"):
            f = ttk.Frame(sample_notebook, style="UIChoicesSample.TFrame", height=30)
            sample_notebook.add(f, text=label)
        sample_notebook.select(0)

        table_host = ttk.Frame(self.sample_surface, style="UIChoicesSample.TFrame")
        table_host.grid(row=4, column=0, sticky="nsew")
        table_host.columnconfigure(0, weight=1)
        table_host.rowconfigure(0, weight=1)
        self.sample_tree = ttk.Treeview(
            table_host,
            columns=("name", "status", "detail"),
            show="headings",
            height=6,
            style="UIChoicesSample.Treeview",
        )
        self.sample_tree.heading("name", text="Name")
        self.sample_tree.heading("status", text="Status")
        self.sample_tree.heading("detail", text="Detail")
        self.sample_tree.column("name", width=150, anchor="w")
        self.sample_tree.column("status", width=110, anchor="w")
        self.sample_tree.column("detail", width=230, anchor="w")
        for index, values in enumerate((
            ("Alpha", "Ready", "Even row"),
            ("Beta", "Working", "Selected row sample"),
            ("Gamma", "Complete", "Even row, long text stays readable"),
            ("Delta", "Waiting", "Odd row, visual change only"),
            ("Epsilon", "Ready", "Even row"),
            ("Zeta", "Waiting", "Odd row"),
        )):
            self.sample_tree.insert(
                "", "end", values=values,
                tags=("evenrow" if index % 2 == 0 else "oddrow",),
            )
        rows = self.sample_tree.get_children()
        if len(rows) > 1:
            self.sample_tree.selection_set(rows[1])
        self.sample_tree.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(table_host, orient="vertical", command=self.sample_tree.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        self.sample_tree.configure(yscrollcommand=scroll.set)

        ttk.Label(
            self.sample_surface,
            text="Sample: buttons • entry • readonly choice • checkbox • tabs • selected row • odd/even table rows",
            style="UIChoicesSample.Muted.TLabel",
        ).grid(row=5, column=0, sticky="w", pady=(9, 0))

        self._build_identity(parent)


    # ---------------------------------------------------- common app identity
    def _build_identity(self, parent):
        identity = ttk.LabelFrame(
            parent,
            text="Application Identity / Version Trace",
            padding=12,
        )
        identity.grid(row=1, column=0, sticky="nsew", pady=(10, 0))
        identity.columnconfigure(0, weight=1)
        identity.rowconfigure(4, weight=1)

        heading = ttk.Frame(identity)
        heading.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        self.identity_icon_image = self._load_identity_icon()
        if self.identity_icon_image is not None:
            ttk.Label(heading, image=self.identity_icon_image).pack(side="left", padx=(0, 8))
        ttk.Label(
            heading,
            textvariable=self.identity_heading_var,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)

        app_source, _globals_dict, _app_self = self._app_identity_context
        ttk.Label(
            identity,
            text=f"File name: {Path(app_source).name}",
            anchor="w",
        ).grid(row=1, column=0, sticky="ew", pady=(0, 6))

        title_row = ttk.Frame(identity)
        title_row.grid(row=2, column=0, sticky="ew", pady=(0, 6))
        title_row.columnconfigure(1, weight=1)
        ttk.Label(title_row, text="Window Title").grid(row=0, column=0, sticky="w", padx=(0, 8))
        ttk.Entry(title_row, textvariable=self.window_title_var).grid(row=0, column=1, sticky="ew")

        actions = ttk.Frame(identity)
        actions.grid(row=3, column=0, sticky="ew", pady=(0, 6))
        ttk.Button(
            actions,
            text="Refresh Identity",
            command=self.refresh_identity,
        ).pack(side="left")
        ttk.Button(
            actions,
            text="Copy Identity",
            command=self.copy_identity,
        ).pack(side="left", padx=(6, 0))
        ttk.Button(
            actions,
            text="Open Poster / About",
            command=self.open_app_guide,
        ).pack(side="left", padx=(6, 0))

        self.identity_text = tk.Text(
            identity,
            height=5,
            wrap="none",
            undo=False,
        )
        self.identity_text.grid(row=4, column=0, sticky="nsew")
        self.identity_text.configure(state="disabled")
        self.refresh_identity()

    def _discover_app_context(self):
        """Return the owning application's identity without mistaking a runner for it.

        Priority is deliberately:
        1. explicit ``host_context`` supplied by the host application;
        2. an owning/bound application object (callbacks or custom widget class);
        3. a call-stack frame that carries strong application metadata such as
           ``file_name`` / ``guide_file`` / ``note``;
        4. this component itself when genuinely run standalone.

        Incidental launchers (Spyder helpers, pytest, code_runner.py, runpy,
        ipykernel, etc.) are never accepted merely because they appear first.
        """
        this_file = Path(__file__).resolve()
        context = self.host_context if isinstance(self.host_context, dict) else {}

        def metadata_from(source_globals=None, extra=None):
            metadata = {}
            if isinstance(source_globals, dict):
                metadata.update(source_globals)
            if isinstance(extra, dict):
                supplied_globals = extra.get("globals")
                if isinstance(supplied_globals, dict):
                    metadata.update(supplied_globals)
                mappings = {
                    "file_name": ("file_name", "source_file_name"),
                    "note": ("note", "purpose", "purpose_note"),
                    "notes": ("notes",),
                    "guide_file": ("guide_file",),
                    "APP_CONFIG_FILE": ("config_file", "app_config_file"),
                    "CONFIG_FILE": ("config_path",),
                    "version": ("version",),
                    "APP_TITLE": ("app_name", "title"),
                    "APP_NAME": ("app_name",),
                }
                for target, source_keys in mappings.items():
                    if target in metadata:
                        continue
                    for source_key in source_keys:
                        value = extra.get(source_key)
                        if value not in (None, ""):
                            metadata[target] = value
                            break
            return metadata

        def normalize_source(value):
            if value in (None, ""):
                return None
            try:
                return Path(str(value)).expanduser().resolve()
            except Exception:
                return None

        runner_stems = {
            "code_runner", "pytest", "py.test", "runpy", "ipykernel_launcher",
            "spydercustomize", "sitecustomize", "pydevconsole", "pydevd",
            "python", "pythonw", "launcher",
        }

        def incidental(path):
            if path is None:
                return True
            try:
                resolved = Path(path).resolve()
            except Exception:
                return True
            if resolved == this_file:
                return False
            stem = resolved.stem.casefold()
            name = resolved.name.casefold()
            text = str(resolved).casefold()
            return (
                stem in runner_stems
                or name.startswith("pytest")
                or "spyder" in text and "site-packages" in text
                or "ipykernel" in text
                or "pydev" in text
            )

        def strong_metadata(meta):
            if not isinstance(meta, dict):
                return False
            return any(meta.get(key) not in (None, "") for key in (
                "file_name", "guide_file", "note", "notes", "APP_TITLE", "APP_NAME"
            ))

        def module_context(obj):
            if obj is None:
                return None
            try:
                module_name = obj.__class__.__module__
                module = sys.modules.get(module_name)
                module_file = normalize_source(getattr(module, "__file__", None))
                module_globals = vars(module) if module is not None else {}
                if module_file and not incidental(module_file) and module_file != this_file:
                    meta = metadata_from(module_globals)
                    if not strong_metadata(meta):
                        return None
                    meta.setdefault("file_name", module_file.name)
                    return module_file, meta, obj
            except Exception:
                pass
            return None

        # 1. Explicit identity always wins.
        supplied_source = (
            context.get("app_file")
            or context.get("source_file")
            or context.get("file_path")
        )
        if supplied_source:
            app_source = normalize_source(supplied_source) or this_file
            metadata = metadata_from(extra=context)
            metadata.setdefault("file_name", app_source.name)
            metadata.setdefault("note", "Not specified")
            return app_source, metadata, context.get("app_self")

        # 2a. Bound callbacks usually belong to the actual host application.
        for callback in (self.save_callback, self.on_apply):
            owner = getattr(callback, "__self__", None) if callback is not None else None
            found = module_context(owner)
            if found is not None:
                return found

        # 2b. A custom parent/window class may itself be defined by the host app.
        current = getattr(self, "master", None)
        seen = set()
        while current is not None and id(current) not in seen:
            seen.add(id(current))
            found = module_context(current)
            if found is not None:
                return found
            current = getattr(current, "master", None)

        # 3. Use stack inspection only when the frame positively identifies an
        # application.  This avoids the original 'first caller = code_runner.py'
        # failure while preserving automatic identity for existing applications
        # that already define file_name/note/guide_file globals.
        try:
            frames = inspect.stack()
        except Exception:
            frames = []
        try:
            for info in frames:
                frame_globals = getattr(info.frame, "f_globals", {}) or {}
                candidate = normalize_source(info.filename)
                if candidate is None or candidate == this_file or incidental(candidate):
                    continue
                if not strong_metadata(frame_globals):
                    continue
                declared = normalize_source(frame_globals.get("__file__")) or candidate
                if incidental(declared):
                    continue
                meta = metadata_from(frame_globals)
                meta.setdefault("file_name", declared.name)
                app_self = info.frame.f_locals.get("self")
                return declared, meta, app_self
        finally:
            try:
                del frames
            except Exception:
                pass

        # 4. True standalone operation: identify the component itself.
        return this_file, globals(), None

    def _app_guide_url(self):
        app_source, globals_dict, _app_self = self._app_identity_context
        guide_name = str(
            globals_dict.get("guide_file")
            or f"{Path(app_source).stem.replace('_', '-')}.html"
        ).strip()
        guide_root = str(
            self.config.get("app_guide_root")
            or self.global_config.get("app_guide_root")
            or APP_GUIDE_ROOT
        ).strip()
        guide_root = resolve_guide_root(guide_root)          # relative -> absolute file: URL
        return f"{guide_root.rstrip('/')}/{guide_name.lstrip('/')}"

    @staticmethod
    def _local_guide_path(guide_url):
        parsed = urlparse(guide_url)
        if parsed.scheme.casefold() != "file":
            return None
        path_text = unquote(parsed.path)
        if os.name == "nt" and path_text.startswith("/") and len(path_text) > 2 and path_text[2] == ":":
            path_text = path_text[1:]
        return Path(path_text)

    def open_app_guide(self):
        guide_url = self._app_guide_url()
        local_path = self._local_guide_path(guide_url)
        if local_path is not None and not local_path.is_file():
            messagebox.showwarning(
                "Poster / About page not found",
                f"The application guide page does not exist:\n{local_path}",
                parent=self.window,
            )
            return False
        try:
            return bool(webbrowser.open_new_tab(guide_url))
        except Exception as exc:
            messagebox.showerror(
                "Poster / About page",
                f"The application guide page could not be opened:\n{exc}",
                parent=self.window,
            )
            return False

    def _about_slug(self):
        guide_path = urlparse(self._app_guide_url()).path
        slug = Path(unquote(guide_path)).stem.strip()
        if slug:
            return slug
        app_source, _globals_dict, _app_self = self._app_identity_context
        return Path(app_source).stem.replace("_", "-")

    def _about_files(self):
        guide_url = self._app_guide_url()
        guide_path = self._local_guide_path(guide_url)
        apps_root = guide_path.parent if guide_path is not None else (resolve_path(APP_GUIDE_ROOT) or Path(APP_GUIDE_ROOT))
        slug = self._about_slug()
        app_source, globals_dict, _app_self = self._app_identity_context
        source_file = str(globals_dict.get("file_name") or Path(app_source).name).strip()
        poster_key = Path(source_file).stem
        json_stem = re.sub(r"[^A-Za-z0-9._-]+", "_", poster_key).strip("._-") or "application"
        about_config = self.global_config.get("about", {}) if isinstance(self.global_config.get("about"), dict) else {}
        json_root = resolve_path(about_config.get("app_json_root")) or (apps_root / "app_json")
        app_dir = Path(self._app_source).resolve().parent
        try:
            names = sorted((item for item in app_dir.iterdir() if item.is_file()), key=lambda item: item.name.casefold())
        except Exception:
            names = []
        image_files = [item for item in names if item.suffix.casefold() in ABOUT_IMAGE_EXTS]
        poster_paths = [item for item in image_files if "poster" in item.name.casefold()]
        splash_paths = [item for item in image_files if "splash" in item.name.casefold()]
        return {
            "slug": slug,
            "guide_url": guide_url,
            "guide_path": guide_path,
            "schema_path": json_root / "file_guide_fields.json",
            "json_path": json_root / f"{json_stem}.json",
            "app_dir": app_dir,
            "poster_pattern": str(app_dir / "*poster*"),
            "poster_paths": poster_paths,
            "splash_pattern": str(app_dir / "*splash*"),
            "splash_paths": splash_paths,
        }

    @staticmethod
    def _read_json_file(path):
        try:
            value = json.loads(Path(path).read_text(encoding="utf-8-sig"))
            if not isinstance(value, dict):
                return {}, "The top level of the JSON file is not an object"
            return value, ""
        except Exception as exc:
            return {}, f"{type(exc).__name__}: {exc}"

    def _schedule_notes_tab(self, parent):
        notebook = getattr(parent, "master", None)
        if isinstance(notebook, ttk.Notebook):
            # Deferred so every host tab exists before Notes indexes them.
            self.after_idle(lambda: self._install_notes_tab(notebook))

    def _install_notes_tab(self, notebook):
        try:
            if getattr(notebook, "_cpc_notes_refresh", None):
                return          # host already attached Notes
            if any(notebook.tab(t, "text") == "Notes" for t in notebook.tabs()):
                return
            import cpc_notes
            source = Path(self._app_source)
            cpc_notes.attach(notebook, source.stem, self.config, directory=source.parent)
            print(f"[cpc_ui_choices] Notes attached: {source.parent / (source.stem + '.en.txt')}")
        except Exception:
            import traceback
            traceback.print_exc()

    def _install_about_tab(self, parent):
        notebook = getattr(parent, "master", None)
        if not isinstance(notebook, ttk.Notebook):
            return None
        for tab_id in notebook.tabs():
            try:
                if notebook.tab(tab_id, "text") == "About":
                    return None
            except Exception:
                pass

        about_tab = ttk.Frame(notebook)
        notebook.add(about_tab, text="About")
        self.about_tab = about_tab
        self._about_host_tab = parent
        notebook.bind("<<NotebookTabChanged>>", self._on_about_tab_changed, add=True)
        about_tab.columnconfigure(0, weight=1)
        about_tab.rowconfigure(2, weight=1)

        header = ttk.LabelFrame(about_tab, text="Application Support", padding=(14, 10))
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=(10, 10))
        icon_path, _splash_path = self._identity_asset_paths()
        self.about_icon_image = self._load_identity_icon()
        if self.about_icon_image is not None:
            ttk.Label(header, image=self.about_icon_image).pack(side="left", padx=(0, 9))
        else:
            ttk.Label(header, text=f"Icon unavailable: {icon_path}").pack(side="left", padx=(0, 9))
        ttk.Label(header, text="Support and Suggestions at").pack(side="left")
        style = ttk.Style(self.window)
        style.configure("AboutLink.TLabel", foreground="#0563c1", font=("TkDefaultFont", 10, "underline"))
        support_link = ttk.Label(header, text="mrBmulti.com/apps.html", style="AboutLink.TLabel", cursor="hand2")
        support_link.pack(side="left", padx=5)
        support_url = str(
            (self.global_config.get("about", {}) or {}).get("support_url")
            or APP_SUPPORT_URL
        )
        support_link.bind("<Button-1>", lambda _event: webbrowser.open_new_tab(support_url))
        ttk.Label(header, text="(C) ChristopherPatrickCotton").pack(side="left")
        font_controls = ttk.Frame(header)
        font_controls.pack(side="right")
        ttk.Label(font_controls, text="Font").pack(side="left", padx=(0, 5))
        try:
            font_families = tuple(sorted(set(tkfont.families(self.window)), key=str.casefold))
        except Exception:
            font_families = (self.about_font_family.get(),)
        font_combo = ttk.Combobox(
            font_controls,
            textvariable=self.about_font_family,
            values=font_families,
            state="readonly",
            width=18,
        )
        font_combo.pack(side="left", padx=(0, 10))
        font_combo.bind("<<ComboboxSelected>>", lambda _event: self._configure_about_fonts())
        ttk.Label(font_controls, text="Text size").pack(side="left", padx=(0, 5))
        ttk.Button(font_controls, text="A−", width=4, command=lambda: self._change_about_font(-1)).pack(side="left")
        ttk.Button(font_controls, text="A+", width=4, command=lambda: self._change_about_font(1)).pack(side="left", padx=(4, 0))

        self.about_source_var = tk.StringVar(value="About data loads when this tab is selected")
        ttk.Label(about_tab, textvariable=self.about_source_var, anchor="w").grid(
            row=1, column=0, sticky="ew", padx=16, pady=(0, 8)
        )

        about_notebook = ttk.Notebook(about_tab)
        about_notebook.grid(row=2, column=0, sticky="nsew", padx=12, pady=(0, 12))
        overview_tab = ttk.Frame(about_notebook)
        details_tab = ttk.Frame(about_notebook)
        about_notebook.add(overview_tab, text="Overview")
        about_notebook.add(details_tab, text="Details")

        overview_tab.columnconfigure(0, weight=1)
        overview_tab.rowconfigure(0, weight=1)
        body = ttk.Frame(overview_tab)
        body.grid(row=0, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1, uniform="about_half")
        body.columnconfigure(1, weight=1, uniform="about_half")
        body.rowconfigure(0, weight=1)
        left = ttk.Frame(body, padding=10)
        right = ttk.Frame(body, padding=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
        right.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
        left.columnconfigure(0, weight=1)
        left.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)
        right.rowconfigure(2, weight=1)

        splash_holder = ttk.Frame(left, height=ABOUT_SPLASH_HEIGHT)
        splash_holder.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        splash_holder.grid_propagate(False)
        self.about_splash_label = ttk.Label(splash_holder, anchor="center")
        self.about_splash_label.place(relx=0.5, rely=0.5, anchor="center")
        self.about_splash_path_var = tk.StringVar(value="")
        self.about_splash_msg_label = ttk.Label(
            left, textvariable=self.about_splash_path_var, anchor="center", justify="center", wraplength=400
        )
        self.about_splash_msg_label.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        self.about_splash_msg_label.grid_remove()

        files_holder = ttk.Frame(left)
        files_holder.grid(row=2, column=0, sticky="nsew")
        files_holder.columnconfigure(0, weight=1)
        files_holder.rowconfigure(1, weight=1)
        self.about_files_status = tk.StringVar(value="")
        ttk.Label(files_holder, textvariable=self.about_files_status, anchor="w").grid(
            row=0, column=0, columnspan=2, sticky="ew", pady=(0, 4)
        )
        self.about_files_tree = ttk.Treeview(
            files_holder, columns=("name", "size"), show="headings", selectmode="browse"
        )
        self.about_files_tree.heading("name", text="File")
        self.about_files_tree.heading("size", text="Size")
        self.about_files_tree.column("name", width=260, anchor="w")
        self.about_files_tree.column("size", width=80, anchor="e", stretch=False)
        self.about_files_tree.grid(row=1, column=0, sticky="nsew")
        files_scroll = ttk.Scrollbar(files_holder, orient="vertical", command=self.about_files_tree.yview)
        files_scroll.grid(row=1, column=1, sticky="ns")
        self.about_files_tree.configure(yscrollcommand=files_scroll.set)
        self.about_files_tree.bind("<Double-1>", lambda _event: self._about_open_selected())
        self.about_files_tree.bind("<Return>", lambda _event: self._about_open_selected())
        self._about_file_paths = {}

        file_actions = ttk.Frame(left)
        file_actions.grid(row=3, column=0, sticky="ew", pady=(6, 0))
        ttk.Button(file_actions, text="Open", command=self._about_open_selected).pack(side="left")
        ttk.Button(file_actions, text="Show in Explorer", command=self._about_explore_selected).pack(
            side="left", padx=(6, 0)
        )
        for link_text, link_target in (("Report ›", "report"), ("Screenshots ›", "screenshots")):
            link = ttk.Label(file_actions, text=link_text, style="AboutLink.TLabel", cursor="hand2")
            link.pack(side="right", padx=(10, 0))
            link.bind("<Button-1>", lambda _event, target=link_target: self._about_goto(target))

        self.about_poster_path_var = tk.StringVar(value="")
        self.about_poster_msg_label = ttk.Label(
            right, textvariable=self.about_poster_path_var, justify="left", anchor="w", wraplength=400
        )
        self.about_poster_msg_label.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.about_poster_msg_label.grid_remove()
        self._about_poster_paths = []
        self.about_poster_combo = ttk.Combobox(right, state="readonly")
        self.about_poster_combo.grid(row=1, column=0, sticky="ew", pady=(0, 6))
        self.about_poster_combo.grid_remove()
        self.about_poster_combo.bind("<<ComboboxSelected>>", self._about_poster_chosen)
        self.about_poster_label = ttk.Label(right, text="", anchor="center", cursor="hand2", justify="center")
        self.about_poster_label.grid(row=2, column=0, sticky="nsew")
        self.about_poster_label.bind("<Configure>", self._schedule_about_poster_resize)

        details_tab.columnconfigure(0, weight=1)
        details_tab.rowconfigure(0, weight=1)
        details_holder = ttk.Frame(details_tab, padding=10)
        details_holder.grid(row=0, column=0, sticky="nsew")
        details_holder.columnconfigure(0, weight=1)
        details_holder.rowconfigure(0, weight=1)
        self.about_details_text = tk.Text(details_holder, wrap="word", undo=False, padx=18, pady=14)
        self.about_details_text.grid(row=0, column=0, sticky="nsew")
        details_scroll = ttk.Scrollbar(details_holder, orient="vertical", command=self.about_details_text.yview)
        details_scroll.grid(row=0, column=1, sticky="ns")
        self.about_details_text.configure(yscrollcommand=details_scroll.set)
        self._configure_about_fonts()

        # About diagnostics are eager, not lazy.  The page must never sit on
        # "not checked yet" placeholders waiting for a tab-change event that
        # may not fire in every host/notebook arrangement.
        try:
            self._populate_about_tab()
            self._about_loaded = True
        except Exception as exc:
            self._show_about_failure(exc, "initializing the About tab")
            self._about_loaded = True
        return about_tab

    def _show_about_failure(self, exc, stage="loading About data"):
        """Show an About failure in the About page itself; never fail silently."""
        error_text = f"{type(exc).__name__}: {exc}" if exc is not None else "Unknown error"
        try:
            files = self._about_files()
        except Exception as path_exc:
            files = {}
            error_text += f"\nPath discovery error: {type(path_exc).__name__}: {path_exc}"

        json_path = files.get("json_path", "not resolved")
        schema_path = files.get("schema_path", "not resolved")
        guide_path = files.get("guide_path", "not resolved")
        poster_pattern = files.get("poster_pattern", "not resolved")
        splash_pattern = files.get("splash_pattern", "not resolved")

        try:
            self.about_source_var.set(f"ABOUT ERROR — {stage}: {error_text}")
        except Exception:
            pass

        message = (
            f"About page failed while {stage}.\n\n"
            f"Error: {error_text}\n\n"
            f"Expected application JSON: {json_path}\n"
            f"Expected field schema: {schema_path}\n"
            f"Expected guide page: {guide_path}\n"
            f"Poster search: {poster_pattern}\n"
            f"Splash search: {splash_pattern}\n"
        )

        for widget_name in ("about_details_text",):
            widget = getattr(self, widget_name, None)
            if widget is None:
                continue
            try:
                widget.configure(state="normal")
                widget.delete("1.0", "end")
                widget.insert("end", "ABOUT LOAD ERROR\n", "about_heading")
                widget.insert("end", message, "about_body")
                widget.configure(state="disabled")
            except Exception:
                pass

        try:
            self._about_message(
                self.about_splash_msg_label, self.about_splash_path_var, f"Splash unavailable — search: {splash_pattern}"
            )
        except Exception:
            pass
        try:
            self._about_message(
                self.about_poster_msg_label, self.about_poster_path_var, f"Poster unavailable — search: {poster_pattern}"
            )
            self.about_poster_label.configure(image="", text="", cursor="")
        except Exception:
            pass

    def _on_about_tab_changed(self, event=None):
        try:
            notebook = event.widget if event is not None else self.about_tab.master
            selected = notebook.nametowidget(notebook.select())
            if selected is self.about_tab and not self._about_loaded:
                self._populate_about_tab()
                self._about_loaded = True
        except Exception as exc:
            self._show_about_failure(exc, "opening the About tab")

    def _populate_about_tab(self):
        files = self._about_files()
        support_url = str(
            (self.global_config.get("about", {}) or {}).get("support_url")
            or APP_SUPPORT_URL
        )
        schema, schema_error = self._read_json_file(files["schema_path"])
        app_data, app_error = self._read_json_file(files["json_path"])
        fields = schema.get("fields") if isinstance(schema.get("fields"), list) else []
        if not fields and app_data:
            fields = [
                {"key": key, "label": str(key).replace("_", " ").title()}
                for key in app_data
                if key != "web_url"
            ]

        for text_widget in (self.about_details_text,):
            text_widget.configure(state="normal")
            text_widget.delete("1.0", "end")

        if not app_data:
            json_path = files["json_path"]
            schema_path = files["schema_path"]
            guide_path = files.get("guide_path")
            poster_pattern = files["poster_pattern"]
            splash_pattern = files["splash_pattern"]

            self.about_source_var.set(f"Expected application JSON: {json_path}")
            self.about_details_text.insert("end", f"{self.app_name}\n", "about_title")
            self.about_details_text.insert(
                "end",
                "About data is unavailable because the expected application documentation JSON was not loaded.\n\n",
                "about_body",
            )
            self.about_details_text.insert("end", "Expected About files\n", "about_heading")
            self.about_details_text.insert("end", f"Application JSON: {json_path}\n", "about_body")
            self.about_details_text.insert("end", f"Field schema: {schema_path}\n", "about_body")
            if guide_path is not None:
                self.about_details_text.insert("end", f"Guide page: {guide_path}\n", "about_body")
            self.about_details_text.insert("end", f"Poster search: {poster_pattern}\n", "about_body")
            self.about_details_text.insert("end", f"Splash search: {splash_pattern}\n\n", "about_body")
            self.about_details_text.insert(
                "end",
                f"Load error: {app_error or 'The JSON file contains no application fields'}",
                "about_body",
            )
        else:
            identity_meta = self._app_identity_context[1] if isinstance(self._app_identity_context[1], dict) else {}
            identity_source = Path(self._app_identity_context[0]).name
            if self.identity_locked:
                # The owning application's explicit identity is authoritative.
                # Documentation JSON may add descriptive fields, but stale/generated
                # identity fields must never replace the running application's identity.
                source_file_value = str(identity_meta.get("file_name") or identity_source).strip()
                app_name_value = str(
                    identity_meta.get("APP_TITLE")
                    or identity_meta.get("APP_NAME")
                    or self.app_name
                ).strip()
                purpose_value = str(identity_meta.get("note") or identity_meta.get("notes") or "").strip()
                source_meta = [
                    source_file_value,
                    app_name_value,
                    str(app_data.get("updated_at") or "").strip(),
                ]
                title = app_name_value
                purpose = purpose_value or str(app_data.get("purpose") or "").strip()
            else:
                source_meta = [
                    str(app_data.get("source_file") or "").strip(),
                    str(app_data.get("app_name") or "").strip(),
                    str(app_data.get("updated_at") or "").strip(),
                ]
                title = str(app_data.get("name") or app_data.get("app_name") or "").strip()
                purpose = str(app_data.get("purpose") or "").strip()

            self.about_source_var.set("Source: " + "  •  ".join(value for value in source_meta if value))

            alternative = str(app_data.get("alternative_name") or "").strip()
            category = str(app_data.get("category") or "").strip()
            tags = str(app_data.get("tags") or "").strip()
            short_description = str(app_data.get("short_description") or "").strip()

            if title:
                self.about_details_text.insert("end", f"{title}\n", "about_title")
            if alternative:
                self.about_details_text.insert("end", f"{alternative}\n", "about_subtitle")
            if category:
                self.about_details_text.insert("end", f"{category}\n", "about_category")
            if tags:
                self.about_details_text.insert("end", f"Tags: {tags}\n", "about_tags")
            if purpose:
                self.about_details_text.insert("end", f"{purpose}\n", "about_purpose")
            if short_description:
                self.about_details_text.insert("end", f"{short_description}\n", "about_body")

            summary_keys = {
                "app_name", "source_file", "updated_at", "name", "alternative_name",
                "category", "tags", "purpose", "short_description", "web_url",
            }
            detail_count = 0
            for field in fields:
                key = str(field.get("key") or "").strip()
                if not key or key in summary_keys or key not in app_data:
                    continue
                value = app_data.get(key)
                if value in (None, "", [], {}):
                    continue
                if isinstance(value, (list, dict)):
                    value = json.dumps(value, indent=2, ensure_ascii=False)
                else:
                    value = str(value).strip()
                label = str(field.get("label") or field.get("marker") or key.replace("_", " ").title())
                if key == "detailed_description":
                    label = "Description"
                self.about_details_text.insert("end", f"{label}\n", "about_heading")
                self.about_details_text.insert("end", f"{value}\n", "about_body")
                detail_count += 1
            if not detail_count:
                self.about_details_text.insert("end", "No additional information", "about_body")
            if schema_error:
                self.about_details_text.insert("end", "Field schema unavailable\n", "about_heading")
                self.about_details_text.insert("end", schema_error, "about_body")

        self.about_details_text.configure(state="disabled")
        self._populate_about_files(files)
        self._about_show_splash(files)
        self._about_setup_posters(files, str(app_data.get("web_url") or support_url))

    # ---------------------------------------------------- About: files, splash, posters
    @staticmethod
    def _about_message(label, var, text):
        """Show a message only when there is one; an empty message hides the line."""
        var.set(text)
        if text:
            label.grid()
        else:
            label.grid_remove()

    @staticmethod
    def _about_size_text(size):
        if size >= 1048576:
            return f"{size / 1048576:.1f} MB"
        if size >= 1024:
            return f"{size / 1024:.0f} KB"
        return f"{size} B"

    def _populate_about_files(self, files):
        tree = self.about_files_tree
        tree.delete(*tree.get_children())
        self._about_file_paths = {}
        app_dir = Path(files["app_dir"])
        try:
            entries = [item for item in app_dir.iterdir() if item.is_file()]
        except Exception as exc:
            self.about_files_status.set(f"Cannot read {app_dir}: {exc}")
            return
        self.about_files_status.set(str(app_dir))
        # HTML first, then everything else, each group by name.
        entries.sort(key=lambda item: (item.suffix.casefold() not in (".html", ".htm"), item.name.casefold()))
        first = None
        for item in entries:
            try:
                size = item.stat().st_size
            except OSError:
                size = 0
            iid = tree.insert("", "end", values=(item.name, self._about_size_text(size)))
            self._about_file_paths[iid] = item
            if first is None:
                first = iid
        if first is not None:
            tree.selection_set(first)
            tree.focus(first)

    def _about_selected_file(self):
        selection = self.about_files_tree.selection()
        return self._about_file_paths.get(selection[0]) if selection else None

    def _about_open_selected(self):
        path = self._about_selected_file()
        if path is None:
            return False
        try:
            if path.suffix.casefold() in (".html", ".htm"):
                return bool(webbrowser.open_new_tab(path.resolve().as_uri()))
            if sys.platform.startswith("win"):
                os.startfile(str(path))  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
            return True
        except Exception as exc:
            messagebox.showerror("About", f"Could not open {path}\n{exc}", parent=self.window)
            return False

    def _about_explore_selected(self):
        path = self._about_selected_file()
        if path is None:
            path = Path(self._app_source).resolve().parent
        return self._reveal_in_file_manager(path)

    def _about_goto(self, target):
        """Jump to the Screenshots or Report tab of this panel."""
        try:
            host = getattr(self, "_about_host_tab", None)
            notebook = getattr(host, "master", None)
            if isinstance(notebook, ttk.Notebook):
                notebook.select(host)
            self.ui_mode_book.select(self.screenshots_tab if target == "screenshots" else self.report_tab)
        except Exception:
            pass

    def _about_show_splash(self, files):
        paths = files["splash_paths"]
        if not paths:
            self._about_message(
                self.about_splash_msg_label,
                self.about_splash_path_var,
                f"Splash MISSING: no image with 'splash' in its name in {files['app_dir']}",
            )
            self.about_splash_label.configure(image="", text="")
            return
        self._about_message(self.about_splash_msg_label, self.about_splash_path_var, "")
        self._set_fixed_about_image(self.about_splash_label, paths[0], ABOUT_SPLASH_HEIGHT)

    def _about_setup_posters(self, files, poster_url):
        paths = list(files["poster_paths"])
        self._about_poster_paths = paths
        self._about_poster_url = poster_url
        self.about_poster_source = None
        self._about_poster_size = None
        if not paths:
            self._about_message(
                self.about_poster_msg_label,
                self.about_poster_path_var,
                f"Poster MISSING: no image with 'poster' in its name in {files['app_dir']}",
            )
            self.about_poster_label.configure(image="", text="", cursor="")
            self.about_poster_combo.grid_remove()
            return
        names = [item.name for item in paths]
        self.about_poster_combo.configure(values=names)
        self.about_poster_combo.set(names[0])
        if len(paths) > 1:
            self.about_poster_combo.grid()
        else:
            self.about_poster_combo.grid_remove()
        self._about_show_poster(paths[0])

    def _about_poster_chosen(self, event=None):
        index = self.about_poster_combo.current()
        if 0 <= index < len(self._about_poster_paths):
            self._about_show_poster(self._about_poster_paths[index])

    def _about_show_poster(self, path):
        self.about_poster_source = None
        self._about_poster_size = None
        problem = ""
        if Image is None or ImageTk is None:
            problem = f"Poster found but Pillow/ImageTk is unavailable: {path}"
        else:
            try:
                # Large posters (several MB) are reduced once to a working size; the
                # panel then rescales that copy as the window changes.
                with Image.open(path) as source:
                    try:
                        source.draft("RGB", (ABOUT_POSTER_WORK_PX, ABOUT_POSTER_WORK_PX))
                    except Exception:
                        pass
                    image = source.convert("RGBA")
                resampling = getattr(Image, "Resampling", Image)
                image.thumbnail((ABOUT_POSTER_WORK_PX, ABOUT_POSTER_WORK_PX), resampling.LANCZOS)
                self.about_poster_source = image
            except Exception as exc:
                problem = f"Poster could not be read: {path} ({type(exc).__name__}: {exc})"
        self._about_message(self.about_poster_msg_label, self.about_poster_path_var, problem)
        if self.about_poster_source is None:
            self.about_poster_label.configure(image="", text="", cursor="")
            return
        self.about_poster_label.configure(text="", cursor="hand2")
        self.about_poster_label.bind(
            "<Button-1>", lambda _event, url=self._about_poster_url: webbrowser.open_new_tab(url)
        )
        self._schedule_about_poster_resize()

    def _configure_about_fonts(self):
        family = str(self.about_font_family.get() or "Segoe UI")
        palette = self._palette(self._normalize_theme(self.theme_var.get()))
        field_colour = palette.get("field", "#ffffff")
        text_colour = palette.get("fg", "#111111")
        muted_colour = palette.get("muted", text_colour)
        selected_colour = palette.get("selected", "#447aa6")
        selected_text = palette.get("selected_fg", "#ffffff")
        for text_widget in (self.about_details_text,):
            if text_widget is None:
                continue
            text_widget.configure(
                font=(family, self.about_font_size),
                background=field_colour,
                foreground=text_colour,
                insertbackground=text_colour,
                selectbackground=selected_colour,
                selectforeground=selected_text,
            )
            text_widget.tag_configure(
                "about_title",
                font=(family, self.about_font_size + 6, "bold"),
                justify="center",
                spacing3=7,
            )
            text_widget.tag_configure(
                "about_subtitle",
                font=(family, self.about_font_size + 1, "italic"),
                foreground=muted_colour,
                justify="center",
                spacing3=4,
            )
            text_widget.tag_configure(
                "about_category",
                font=(family, max(7, self.about_font_size - 1)),
                foreground=muted_colour,
                justify="center",
                spacing3=5,
            )
            text_widget.tag_configure(
                "about_tags",
                font=(family, max(7, self.about_font_size - 1)),
                foreground=muted_colour,
                spacing3=8,
            )
            text_widget.tag_configure(
                "about_purpose",
                font=(family, self.about_font_size, "italic"),
                spacing3=9,
            )
            text_widget.tag_configure(
                "about_heading",
                font=(family, self.about_font_size + 1, "bold"),
                spacing1=10,
                spacing3=4,
            )
            text_widget.tag_configure(
                "about_body",
                font=(family, self.about_font_size),
                spacing3=8,
            )
            text_widget.tag_configure(
                "about_continue",
                font=(family, max(7, self.about_font_size - 1), "italic"),
                foreground=muted_colour,
                justify="center",
                spacing1=10,
            )

    def _change_about_font(self, amount):
        self.about_font_size = min(24, max(7, self.about_font_size + int(amount)))
        self._configure_about_fonts()

    def _set_fixed_about_image(self, label, path, target_height):
        if Image is None or ImageTk is None:
            label.configure(image="", text=f"Image unavailable\nPillow/ImageTk not available\nExpected: {path}", justify="center")
            return False
        if not Path(path).is_file():
            label.configure(image="", text=f"Image unavailable\nFile not found\nExpected: {path}", justify="center")
            return False
        try:
            with Image.open(path) as source:
                image = source.convert("RGBA")
                width = max(1, round(image.width * int(target_height) / image.height))
                resampling = getattr(Image, "Resampling", Image)
                image = image.resize((width, int(target_height)), resampling.LANCZOS)
                self.about_splash_image = ImageTk.PhotoImage(image, master=self)
            label.configure(image=self.about_splash_image, text="")
            return True
        except Exception as exc:
            label.configure(
                image="",
                text=f"Image load error\n{type(exc).__name__}: {exc}\nExpected: {path}",
                justify="center",
            )
            return False

    def _schedule_about_poster_resize(self, event=None):
        try:
            if self._about_resize_after is not None:
                self.after_cancel(self._about_resize_after)
            self._about_resize_after = self.after(120, self._resize_about_poster)
        except Exception:
            self._about_resize_after = None

    def _resize_about_poster(self, event=None):
        self._about_resize_after = None
        if self.about_poster_source is None or ImageTk is None:
            return
        try:
            width = max(40, int(getattr(event, "width", self.about_poster_label.winfo_width())) - 20)
            height = max(40, int(getattr(event, "height", self.about_poster_label.winfo_height())) - 20)
            target_size = (width, height)
            if target_size == self._about_poster_size:
                return
            self._about_poster_size = target_size
            image = self.about_poster_source.copy()
            resampling = getattr(Image, "Resampling", Image)
            image.thumbnail((width, height), resampling.LANCZOS)
            self.about_poster_image = ImageTk.PhotoImage(image, master=self)
            self.about_poster_label.configure(image=self.about_poster_image, text="")
        except Exception as exc:
            self.about_poster_label.configure(
                image="",
                text=f"Poster resize/load error\n{type(exc).__name__}: {exc}",
                justify="center",
            )

    def _identity_asset_paths(self):
        app_source, _globals_dict, _app_self = self._app_identity_context
        icon_func = getattr(self.theme_module, "app_icon_path", None) if self.theme_module else None
        splash_func = getattr(self.theme_module, "app_splash_path", None) if self.theme_module else None
        try:
            icon_path = Path(icon_func(app_source)) if callable(icon_func) else Path(app_source).with_suffix(".ico")
        except Exception:
            icon_path = Path(app_source).with_suffix(".ico")
        try:
            splash_path = Path(splash_func(app_source)) if callable(splash_func) else Path(app_source).with_name(f"{Path(app_source).stem}_splash.png")
        except Exception:
            splash_path = Path(app_source).with_name(f"{Path(app_source).stem}_splash.png")
        return icon_path, splash_path

    def _load_identity_icon(self):
        if Image is None or ImageTk is None:
            return None
        icon_path, _splash_path = self._identity_asset_paths()
        try:
            with Image.open(icon_path) as source:
                image = source.convert("RGBA")
                resampling = getattr(Image, "Resampling", Image)
                image.thumbnail((32, 32), resampling.LANCZOS)
                return ImageTk.PhotoImage(image, master=self)
        except Exception:
            return None

    @staticmethod
    def _normalize_candidate_path(value, base_dir):
        if value in (None, ""):
            return None
        try:
            path = Path(str(value)).expanduser()
        except Exception:
            return None

        if not path.is_absolute():
            try:
                path = Path(base_dir) / path
            except Exception:
                pass

        try:
            return path.resolve()
        except Exception:
            return path

    def _discover_config_path(self, app_source, globals_dict, app_self):
        base_dir = app_source.parent

        if app_self is not None:
            for attr in (
                "config_path",
                "config_file",
                "config_file_path",
                "app_config_file",
                "settings_path",
                "settings_file",
            ):
                try:
                    value = getattr(app_self, attr)
                except Exception:
                    continue
                path = self._normalize_candidate_path(value, base_dir)
                if path is not None:
                    return path

        for name in (
            "APP_CONFIG_FILE",
            "CONFIG_FILE",
            "CONFIG_PATH",
            "APP_CONFIG_PATH",
            "SETTINGS_FILE",
            "SETTINGS_PATH",
        ):
            value = globals_dict.get(name)
            path = self._normalize_candidate_path(value, base_dir)
            if path is not None:
                return path

        try:
            return app_source.with_suffix(".json")
        except Exception:
            return None

    @staticmethod
    def _format_identity_time(value):
        try:
            return datetime.fromtimestamp(float(value)).strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        except Exception:
            return "Not available"

    @staticmethod
    def _format_identity_size(value):
        try:
            value = int(value)
        except Exception:
            return "Not available"

        size = float(value)
        for unit in ("B", "KB", "MB", "GB"):
            if size < 1024.0 or unit == "GB":
                if unit == "B":
                    return f"{int(size)} {unit}"
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{value} B"

    @staticmethod
    def _identity_hash(path, length=10):
        try:
            path = Path(path)
            if not path.is_file():
                return "Not available"
            digest = hashlib.sha256()
            with path.open("rb") as handle:
                while True:
                    chunk = handle.read(1024 * 1024)
                    if not chunk:
                        break
                    digest.update(chunk)
            return digest.hexdigest()[:length].upper()
        except Exception:
            return "Not available"

    def _identity_file_info(self, path, fingerprint=False):
        if path is None:
            return {
                "path": "Not specified",
                "modified": "Not available",
                "date": "Not available",
                "size": "Not available",
                "fingerprint": "Not available",
            }

        try:
            path = Path(path).resolve()
        except Exception:
            path = Path(str(path))

        try:
            stat = path.stat()
            modified = self._format_identity_time(stat.st_mtime)
            try:
                date_text = datetime.fromtimestamp(stat.st_mtime).strftime(
                    "%Y-%m-%d"
                )
            except Exception:
                date_text = "Not available"
            return {
                "path": str(path),
                "modified": modified,
                "date": date_text,
                "size": self._format_identity_size(stat.st_size),
                "fingerprint": (
                    self._identity_hash(path)
                    if fingerprint
                    else "Not requested"
                ),
            }
        except Exception:
            return {
                "path": str(path),
                "modified": "Not available",
                "date": "Not available",
                "size": "Not available",
                "fingerprint": "Not available",
            }

    def _identity_value(self):
        app_source, globals_dict, app_self = (
            getattr(self, "_app_identity_context", None)
            or self._discover_app_context()
        )

        if getattr(sys, "frozen", False):
            running_path = Path(sys.executable).resolve()
            running_type = (
                running_path.suffix.lstrip(".").upper() or "EXE"
            )
        else:
            running_path = app_source
            running_type = (
                running_path.suffix.lstrip(".").upper() or "PY"
            )

        config_path = self._discover_config_path(
            app_source,
            globals_dict,
            app_self,
        )

        running = self._identity_file_info(
            running_path,
            fingerprint=True,
        )
        config = self._identity_file_info(config_path)
        icon_path, splash_path = self._identity_asset_paths()
        splash_height = int(getattr(self.theme_module, "APP_SPLASH_HEIGHT", 400)) if self.theme_module else 400
        splash_duration = int(self.global_config.get("splash_duration_ms", 2000))
        splash_timeout = int((self.global_config.get("startup", {}) or {}).get("splash_timeout_ms", 6000))
        actual_file_name = Path(app_source).name
        declared_file_name = str(globals_dict.get("file_name") or actual_file_name)
        purpose_note = str(globals_dict.get("note") or globals_dict.get("notes") or "Not specified")
        if self.identity_locked:
            # Application identity is not the editable window title.  A saved
            # title from another/older application must never rename this app
            # in the Identity/About documentation.
            window_title = str(self.app_name or APP_TITLE).strip() or APP_TITLE
        else:
            window_title = str(self.window_title_var.get() or self.app_name).strip() or self.app_name

        try:
            pc_name = (
                socket.gethostname()
                or os.environ.get("COMPUTERNAME", "")
            )
        except Exception:
            pc_name = os.environ.get("COMPUTERNAME", "")

        try:
            user_name = getpass.getuser()
        except Exception:
            user_name = os.environ.get("USERNAME", "")

        launch_text = _UI_CHOICES_LAUNCH_TIME.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        lines = [
            f"Application: {window_title}",
            f"File name: {actual_file_name}",
            f"Source file_name: {declared_file_name}",
            f"Purpose note: {purpose_note}",
            f"Running as: {running_type}",
            f"Running file: {running['path']}",
            f"Version: {running['date']} | "
            f"{running['size']} | {running['fingerprint']}",
            f"Icon file: {icon_path}",
            f"Splash: {splash_path} | {splash_height} px high | {splash_duration / 1000:g} s minimum | {splash_timeout / 1000:g} s timeout | original ratio",
            f"Poster / About: {self._app_guide_url()}",
            f"File modified: {running['modified']}",
            f"File size: {running['size']}",
            f"Fingerprint: {running['fingerprint']}",
        ]

        if str(app_source) != str(running_path):
            source = self._identity_file_info(app_source)
            lines.extend(
                [
                    f"Source/app file: {source['path']}",
                    f"Source/app modified: {source['modified']}",
                ]
            )

        lines.extend(
            [
                f"Config file: {config['path']}",
                f"Config modified: {config['modified']}",
                f"PC: {pc_name}",
                f"User: {user_name}",
                f"Launch time: {launch_text}",
                f"Mode: {'Embedded / Set' if self.embedded else 'Standalone'}",
                f"PID: {os.getpid()}",
                f"Python: {platform.python_version()}",
                f"Python executable: {sys.executable}",
                f"Working directory: {os.getcwd()}",
                f"Common UI Choices: v{version}",
            ]
        )

        return "\n".join(lines), (
            f"{running['date']} | "
            f"{running['size']} | {running['fingerprint']}"
        )

    def refresh_identity(self):
        if not hasattr(self, "identity_text"):
            return

        value, summary = self._identity_value()
        self.identity_summary_var.set(summary)
        if self.identity_locked:
            title = str(self.app_name or APP_TITLE).strip() or APP_TITLE
        else:
            title = str(self.window_title_var.get() or self.app_name).strip() or self.app_name
        self.identity_heading_var.set(f"{title}\n{summary}")

        self.identity_text.configure(state="normal")
        self.identity_text.delete("1.0", "end")
        self.identity_text.insert("1.0", value)
        self.identity_text.configure(state="disabled")

    def copy_identity(self):
        value, _summary = self._identity_value()
        try:
            self.window.clipboard_clear()
            self.window.clipboard_append(value)
            self.window.update_idletasks()
        except Exception:
            pass

    def _sync_gateway_identity(self):
        """Publish this application's existing identity fields to its Gateway record."""
        try:
            from gateway_controller import update_gateway_identity_record
        except Exception:
            return False
        try:
            app_source, metadata, _app_self = self._app_identity_context
            metadata = metadata if isinstance(metadata, dict) else {}
            application_identity = str(
                metadata.get("APP_TITLE")
                or metadata.get("APP_NAME")
                or metadata.get("app_name")
                or self.app_name
                or ""
            ).strip()
            purpose_note = str(metadata.get("note") or metadata.get("notes") or "").strip()
            declared_version = metadata.get("version", "")
            window_title = str(self.window_title_var.get() or self.app_name or "").strip()
            return bool(update_gateway_identity_record(
                app_source,
                application_identity=application_identity,
                window_title=window_title,
                version=declared_version,
                purpose_note=purpose_note,
            ))
        except Exception:
            return False

    # ------------------------------------------------------------- public API
    def apply(self, save=True):
        """Apply standard choices.  Mutates the caller's config dict in-place."""
        if self._palette_override is not None:
            # Unsaved builder colours cannot be stored in config by name, so save them first.
            self._save_builder_theme()
            self._palette_override = None
        theme = self._normalize_theme(self.theme_var.get())
        density = self._normalize_density(self.density_var.get())
        self.theme_var.set(theme)
        self.density_var.set(density)
        self.config["ui_theme_name"] = theme
        self._saved_theme_name = theme
        self.config["ui_density"] = density
        self.config["language"] = self.language_var.get()
        self._store_auto_settings()
        appearance = self._appearance_values()
        appearance["theme"] = theme
        appearance["density"] = density
        self.config["appearance"] = appearance
        window_title = str(self.window_title_var.get() or self.app_name).strip() or self.app_name
        self.window_title_var.set(window_title)
        self.config["window_title"] = window_title
        self._store_window_fields()

        # Embedded children must not take ownership of their host's root theme.
        if not self.embedded and self.theme_module is not None:
            apply_theme = getattr(self.theme_module, "apply_theme", None)
            if callable(apply_theme):
                try:
                    apply_theme(self.window, theme, density=density)
                except Exception:
                    pass
            self._apply_saved_window_size()
            try:
                self.window.title(window_title)
            except Exception:
                pass

        self._refresh_app_treeviews()
        self.update_preview()
        self.refresh_state_summary()
        self.refresh_identity()
        if callable(self.on_apply):
            try:
                self.on_apply(theme, density, self.config)
            except TypeError:
                try:
                    self.on_apply(theme, density)
                except TypeError:
                    self.on_apply()
        if save:
            self._save_config()
        return theme, density

    def save(self):
        return self.apply(save=True)

    def _refresh_app_treeviews(self):
        """Re-stripe the application's tables after a theme change (not our previews)."""
        try:
            import cpc_treeviews as _tv
            try:
                _tv.refresh_treeview_colors(self.window, skip=str(self))
            except TypeError:
                # Older cpc_treeviews without the skip option: refresh everything,
                # then restore our own preview tables.
                _tv.refresh_treeview_colors(self.window)
                try:
                    self.update_expert_preview()
                except Exception:
                    pass
        except Exception:
            pass

    def _stripe_problems(self):
        """Tables whose odd/even colours differ from the applied theme (not our previews)."""
        try:
            import cpc_treeviews as _tv
            return [p for p in _tv.check_treeview_stripes(self.window) if not str(p[0]).startswith(str(self))]
        except Exception:
            return None

    def restore_defaults(self):
        self._hover_stop()
        self._palette_override = None
        self.auto_enabled_var.set(False)
        self.language_var.set("en")
        self.theme_var.set(self._default_theme())
        self.density_var.set(self._default_density())
        self.window_width_var.set(str(self.default_window[0]))
        self.window_height_var.set(str(self.default_window[1]))
        self.window_title_var.set(self.app_name)
        ui_defaults = self.global_config.get("ui_defaults", {}) if isinstance(self.global_config.get("ui_defaults"), dict) else {}
        self.interface_font_var.set(str(ui_defaults.get("interface_font") or ui_defaults.get("font_family") or "Segoe UI"))
        self.reading_font_var.set(str(ui_defaults.get("reading_font") or "Segoe UI"))
        self.monospace_font_var.set(str(ui_defaults.get("monospace_font") or "Consolas"))
        self.font_size_percent_var.set(str(ui_defaults.get("font_size_percent") or 100))
        self.update_preview()

    def capture_current_size(self, update_saved=True):
        try:
            self.window.update_idletasks()
            width = int(self.window.winfo_width())
            height = int(self.window.winfo_height())
        except Exception:
            return None
        self.current_size_var.set(f"Current size: {width} × {height}")
        if update_saved and not self.embedded:
            self.window_width_var.set(str(width))
            self.window_height_var.set(str(height))
            self.config["window_width"] = width
            self.config["window_height"] = height
            self.refresh_state_summary()
        return width, height

    def refresh_from_config(self):
        self._hover_stop()
        self._palette_override = None
        self._saved_theme_name = self._normalize_theme(self.config.get("ui_theme_name") or self.theme_var.get())
        self._load_auto_vars()
        self.global_config = load_global_config()
        self.language_var.set(str(self.config.get("language") or "en"))
        if hasattr(self, "language_list"):
            self._refresh_languages()
        self.theme_var.set(self._normalize_theme(self.config.get("ui_theme_name") or self.theme_var.get()))
        self.density_var.set(self._normalize_density(self.config.get("ui_density") or self.density_var.get()))
        self._refresh_theme_filter()
        self._update_theme_number()
        self.window_width_var.set(str(self.config.get("window_width") or self.default_window[0]))
        self.window_height_var.set(str(self.config.get("window_height") or self.default_window[1]))
        self.window_title_var.set(str(self.config.get("window_title") or self.app_name))
        appearance = self.config.get("appearance") if isinstance(self.config.get("appearance"), dict) else {}
        ui_defaults = self.global_config.get("ui_defaults", {}) if isinstance(self.global_config.get("ui_defaults"), dict) else {}
        self.interface_font_var.set(str(appearance.get("interface_font") or ui_defaults.get("interface_font") or ui_defaults.get("font_family") or "Segoe UI"))
        self.reading_font_var.set(str(appearance.get("reading_font") or ui_defaults.get("reading_font") or "Segoe UI"))
        self.monospace_font_var.set(str(appearance.get("monospace_font") or ui_defaults.get("monospace_font") or "Consolas"))
        self.font_size_percent_var.set(str(appearance.get("font_size_percent") or ui_defaults.get("font_size_percent") or 100))
        self.mode_var.set(
            "Attached mode: the host application owns its top-level window and overall theme. "
            "The values here are retained for this component/standalone use."
            if self.embedded
            else "Standalone mode: saved width and height are restored when this application next opens."
        )
        self.refresh_state_summary()
        if self.identity_text is not None:
            self.refresh_identity()

    def refresh_state_summary(self):
        self.state_summary_var.set(
            "Last tab: {tab}\nLast subtab: {subtab}\nLast record/item: {record}\n"
            "Saved window: {width} × {height}".format(
                tab=self.config.get("last_tab") or "—",
                subtab=self.config.get("last_subtab") or "—",
                record=self.config.get("last_record_id") or "—",
                width=self.config.get("window_width") or self.window_width_var.get() or "—",
                height=self.config.get("window_height") or self.window_height_var.get() or "—",
            )
        )

    def update_preview(self):
        theme = self._normalize_theme(self.theme_var.get())
        density = self._normalize_density(self.density_var.get())
        self.theme_var.set(theme)
        self._update_theme_number()
        palette = self._palette(theme)
        d = self._density_palette(density)
        self._configure_preview_styles(palette, d)
        self._update_swatches(palette)
        tags = ()
        tag_func = getattr(self.theme_module, "theme_tags", None) if self.theme_module else None
        if callable(tag_func):
            try:
                tags = tuple(tag_func(theme))
            except Exception:
                tags = ()
        family = " · ".join(tags)
        suffix = f"  [{family}]" if family else ""
        if self._palette_override is not None:
            self.palette_summary_var.set(
                "Previewing your own colours (not saved yet) with "
                f"{density.lower()} spacing. Save as my theme, or Apply, keeps them."
            )
            self._draw_quick_tiles()
            if getattr(self, "about_details_text", None) is not None:
                self._configure_about_fonts()
            self.update_expert_preview()
            return
        self.palette_summary_var.set(
            f"Previewing {theme}{suffix} with {density.lower()} spacing and odd/even table rows. Apply changes the application; "
            "selecting here changes only this sample."
        )
        if getattr(self, "about_details_text", None) is not None:
            self._configure_about_fonts()
        self._draw_quick_tiles()
        self.update_expert_preview()

    def capture_into_config(self):
        """Store visible choices without applying a theme or saving to disk."""
        visible = self._hover_base[0] if (self._hover_active and self._hover_base) else self.theme_var.get()
        self.config["ui_theme_name"] = self._normalize_theme(visible)
        self._store_auto_settings()
        self.config["ui_density"] = self._normalize_density(self.density_var.get())
        appearance = self._appearance_values()
        appearance["theme"] = self.config["ui_theme_name"]
        appearance["density"] = self.config["ui_density"]
        self.config["appearance"] = appearance
        self.config["window_title"] = str(self.window_title_var.get() or self.app_name).strip() or self.app_name
        self._store_window_fields()
        return self.config

    # --------------------------------------------------------------- internals
    def _theme_names(self, filter_text=""):
        mod = self.theme_module
        names = ()
        filtered_by_module = False
        if mod is not None:
            func = getattr(mod, "theme_names", None)
            if callable(func):
                try:
                    names = tuple(str(v) for v in func(filter_text=filter_text))
                    # The module did the filtering itself: an empty result means "no match",
                    # not "filtering unsupported", so it must not fall back to every theme.
                    filtered_by_module = True
                except TypeError:
                    try:
                        names = tuple(str(v) for v in func())
                    except Exception:
                        names = ()
                except Exception:
                    names = ()
            if not names and not filtered_by_module:
                values = getattr(mod, "THEMES", None)
                if isinstance(values, dict) and values:
                    names = tuple(values.keys())
        if not names and not filtered_by_module:
            names = FALLBACK_THEMES

        tokens = [token.lower() for token in str(filter_text or "").split() if token.strip()]
        if tokens and (mod is None or not callable(getattr(mod, "theme_names", None))):
            names = tuple(name for name in names if all(token in name.lower() for token in tokens))
        return names

    # ------------------------------------------------ theme sub-tabs (progressive)
    def _build_theme_tabs(self, appearance):
        """Quick (short curated set) -> All themes (full catalogue) -> Build your own."""
        self.theme_tabs = ttk.Notebook(appearance)
        self.theme_tabs.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        quick = ttk.Frame(self.theme_tabs, padding=8)
        every = ttk.Frame(self.theme_tabs, padding=8)
        build = ttk.Frame(self.theme_tabs, padding=8)
        auto = ttk.Frame(self.theme_tabs, padding=8)
        self.theme_tabs.add(quick, text="Quick")
        self.theme_tabs.add(every, text="All themes")
        self.theme_tabs.add(build, text="Build")
        self.theme_tabs.add(auto, text="Auto")
        self._build_quick_scroller(quick)
        self._build_all_themes_tab(every)
        self._build_builder_tab(build)
        self._build_auto_tab(auto)

    def _build_quick_scroller(self, outer):
        """Quick tiles live in a fixed-height area that scrolls vertically."""
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)
        try:
            bg = ttk.Style(self.window).lookup("TFrame", "background") or self.window.cget("bg")
        except Exception:
            bg = "#f0f0f0"
        canvas = tk.Canvas(outer, height=215, highlightthickness=0, borderwidth=0, background=bg, yscrollincrement=20)
        canvas.grid(row=0, column=0, sticky="nsew")
        bar = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        bar.grid(row=0, column=1, sticky="ns", padx=(4, 0))
        canvas.configure(yscrollcommand=bar.set)
        inner = ttk.Frame(canvas)
        window_id = canvas.create_window((0, 0), window=inner, anchor="nw")
        inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")), add="+")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window_id, width=e.width), add="+")
        self._quick_canvas = canvas
        self._quick_footer = ttk.Frame(outer)
        self._quick_footer.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self._quick_footer.columnconfigure(0, weight=1)
        self._build_quick_tab(inner)

    @staticmethod
    def _auto_wrap(frame, *labels):
        """Keep wrapped labels inside a column of any width (no clipped sentences)."""
        def fit(_event=None):
            width = max(160, frame.winfo_width() - 24)
            for label in labels:
                label.configure(wraplength=width)
        frame.bind("<Configure>", fit, add="+")

    def _quick_theme_names(self):
        func = getattr(self.theme_module, "quick_theme_names", None) if self.theme_module else None
        if callable(func):
            try:
                names = tuple(str(v) for v in func())
                if names:
                    return names
            except Exception:
                pass
        return FALLBACK_THEMES

    def _quick_sections(self):
        """Quick tiles grouped from the real theme catalogue (no private copies)."""
        available = list(self._theme_names())
        used = set()
        sections = []
        picks = [n for n in self._quick_theme_names() if n in available or not available]
        sections.append(("Quick picks", picks))
        used.update(picks)
        groups = (
            ("Pastel", lambda n: n.startswith("Pastel ")),
            ("Bright", lambda n: n.startswith("Bright ")),
            ("Paper and stone", lambda n: n.split()[0] in ("Paper", "Stone", "Cloud", "Linen")),
        )
        for title, test in groups:
            names = [n for n in available if test(n) and n not in used]
            if names:
                sections.append((title, names))
                used.update(names)
        return sections

    def _build_quick_tab(self, parent):
        intro = ttk.Label(
            parent,
            text="Point at a look to preview it, click to keep it, then Apply. Revert goes back to the saved theme.",
            justify="left", wraplength=410,
        )
        intro.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))
        self._quick_built = []
        for title, names in self._quick_sections():
            heading = ttk.Label(parent, text=title, font=("TkDefaultFont", 9, "bold"))
            for name in names:
                tile = tk.Canvas(parent, width=84, height=62, highlightthickness=0, bd=0, cursor="hand2")
                tile.bind("<Button-1>", lambda _e, n=name: self._choose_theme(n))
                tile.bind("<Enter>", lambda _e, n=name: self._hover_theme(n))
                tile.bind("<Leave>", lambda _e: self._hover_end())
                tile.bind("<Configure>", lambda _e, n=name, c=tile: self._draw_quick_tile(n, c, self._quick_current()), add="+")
                self._quick_tiles[name] = tile
            self._quick_built.append((heading, names))
        self._quick_parent = parent
        self._quick_per_line = 0
        footer = getattr(self, "_quick_footer", None) or parent
        self._quick_note_label = ttk.Label(footer, textvariable=self.quick_note_var, justify="left", wraplength=400)
        self._quick_links = ttk.Frame(footer)
        self._revert_button = ttk.Button(self._quick_links, text="Revert to saved theme", command=self._revert_theme)
        self._revert_button.grid(row=0, column=0, sticky="w")
        ttk.Button(self._quick_links, text="Contact sheet", command=self._make_contact_sheet_all).grid(
            row=0, column=1, sticky="w", padx=(8, 0))
        ttk.Button(self._quick_links, text="More themes", command=lambda: self.theme_tabs.select(1)).grid(
            row=1, column=0, sticky="w", pady=(6, 0))
        ttk.Button(self._quick_links, text="Build your own", command=lambda: self.theme_tabs.select(2)).grid(
            row=1, column=1, sticky="w", padx=(8, 0), pady=(6, 0))
        ttk.Button(self._quick_links, text="Auto day/night", command=lambda: self.theme_tabs.select(3)).grid(
            row=1, column=2, sticky="w", padx=(8, 0), pady=(6, 0))
        self._auto_wrap(parent, intro)
        self._quick_note_label.grid(row=0, column=0, sticky="w")
        self._quick_links.grid(row=1, column=0, sticky="w", pady=(6, 0))
        parent.bind("<Configure>", self._layout_quick_tiles, add="+")
        self._layout_quick_tiles()

    def _layout_quick_tiles(self, event=None):
        """Section headings with 4 tiles per line when there is room, otherwise 3."""
        parent = getattr(self, "_quick_parent", None)
        if parent is None or not self._quick_tiles:
            return
        per_line = 4 if parent.winfo_width() >= 400 else 3
        if per_line == self._quick_per_line:
            return
        self._quick_per_line = per_line
        for col in range(4):
            if col < per_line:
                parent.columnconfigure(col, weight=1, uniform="quick")
            else:
                parent.columnconfigure(col, weight=0, uniform="")
        row = 1
        for heading, names in self._quick_built:
            heading.grid(row=row, column=0, columnspan=4, sticky="w", pady=(8, 0))
            row += 1
            for index, name in enumerate(names):
                r, c = divmod(index, per_line)
                self._quick_tiles[name].grid(row=row + r, column=c, padx=3, pady=3)
            row += (len(names) - 1) // per_line + 1

    def _quick_current(self):
        return None if self._palette_override is not None else self._normalize_theme(self.theme_var.get())

    def _draw_quick_tile(self, name, tile, current=None):
        """Draw one tile from its real width, so a squeezed column never clips it."""
        c = self._quick_palettes.get(name)
        if c is None:
            c = self._quick_palettes[name] = self._palette(name, use_override=False)
        even, odd = self._row_colours(c)
        w = max(60, int(tile.winfo_width()))
        h = 62
        tile.delete("all")
        tile.create_rectangle(0, 0, w, h, fill=c["bg"], outline="")
        tile.create_rectangle(4, 4, w - 4, 16, fill=c["panel"], outline="")
        number = self._theme_number(name)
        if isinstance(number, int):
            tile.create_text(w - 7, 10, text=f"{number:03d}", anchor="e", fill=c.get("heading_fg", c["fg"]),
                             font=("TkDefaultFont", 7, "bold"))
        tile.create_rectangle(4, 16, w - 4, 24, fill=even, outline="")
        tile.create_rectangle(4, 24, w - 4, 32, fill=c["selected"], outline="")
        tile.create_rectangle(4, 32, w - 4, 40, fill=odd, outline="")
        tile.create_text(w / 2, 51, text=name, fill=c.get("label_fg", c["fg"]), width=w - 6,
                         font=("TkDefaultFont", 7), justify="center")
        if name == current:
            tile.create_rectangle(1, 1, w - 1, h - 1, outline=c["selected"], width=3)

    def _draw_quick_tiles(self):
        if not self._quick_tiles:
            return
        current = self._quick_current()
        for name, tile in self._quick_tiles.items():
            self._draw_quick_tile(name, tile, current)
        self.quick_note_var.set(self._quick_note_text(current))
        button = getattr(self, "_revert_button", None)
        if button is not None:
            differs = self._palette_override is not None or current != self._saved_theme()
            try:
                button.state(["!disabled"] if differs else ["disabled"])
            except Exception:
                pass

    def _theme_label(self, name):
        number = self._theme_number(name)
        return f"{name} (No. {number:03d})" if isinstance(number, int) else str(name)

    def _saved_theme(self):
        return self._normalize_theme(self._saved_theme_name or self._default_theme())

    def _quick_note_text(self, current):
        if self._palette_override is not None:
            return "Showing your unsaved custom colours (Build tab)."
        saved = self._saved_theme()
        if self._hover_active:
            return (f"Previewing: {self._theme_label(current)} - click to keep it, or move away to go back. "
                    f"Saved: {self._theme_label(saved)}")
        if current != saved:
            return (f"Selected: {self._theme_label(current)} - not applied yet. "
                    f"Saved: {self._theme_label(saved)}")
        extra = "" if current in self._quick_tiles else "  (not in this short list; see All themes)"
        return f"Current: {self._theme_label(current)}{extra}"

    # --------------------------------------------------- hover preview / revert
    def _hover_stop(self):
        for attr in ("_hover_enter_id", "_hover_leave_id"):
            handle = getattr(self, attr, None)
            if handle:
                try:
                    self.after_cancel(handle)
                except Exception:
                    pass
            setattr(self, attr, None)
        self._hover_active = False

    def _hover_theme(self, name):
        """Pointer is over a tile: preview it in the sample after a short pause."""
        for attr in ("_hover_enter_id", "_hover_leave_id"):
            handle = getattr(self, attr, None)
            if handle:
                try:
                    self.after_cancel(handle)
                except Exception:
                    pass
                setattr(self, attr, None)
        self._hover_enter_id = self.after(70, lambda n=name: self._hover_begin(n))

    def _hover_begin(self, name):
        self._hover_enter_id = None
        name = self._normalize_theme(name)
        if not self._hover_active:
            self._hover_base = (self.theme_var.get(), self._palette_override)
            self._hover_active = True
        self._palette_override = None
        self.theme_var.set(name)
        self.update_preview()

    def _hover_end(self):
        """Pointer left a tile: go back to what was selected, unless another tile takes over."""
        if self._hover_enter_id:
            try:
                self.after_cancel(self._hover_enter_id)
            except Exception:
                pass
            self._hover_enter_id = None
        if self._hover_active and not self._hover_leave_id:
            self._hover_leave_id = self.after(140, self._hover_restore)

    def _hover_restore(self):
        self._hover_leave_id = None
        if not self._hover_active or not self._hover_base:
            return
        theme, override = self._hover_base
        self._hover_active = False
        self._palette_override = override
        self.theme_var.set(theme)
        self.update_preview()

    def _revert_theme(self):
        """Back to the saved theme, dropping any selection or unsaved custom colours."""
        self._hover_stop()
        self._palette_override = None
        self.theme_var.set(self._saved_theme())
        self.update_preview()

    def _choose_theme(self, name):
        self._hover_stop()
        self._palette_override = None
        self.theme_var.set(self._normalize_theme(name))
        self._update_theme_number()
        self.update_preview()

    def _build_all_themes_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        ttk.Label(parent, text="Theme").grid(row=0, column=0, sticky="w", pady=5)
        theme_line = ttk.Frame(parent)
        theme_line.grid(row=0, column=1, sticky="ew", padx=(8, 0), pady=5)
        theme_line.columnconfigure(0, weight=1)
        self.theme_combo = ttk.Combobox(
            theme_line,
            textvariable=self.theme_var,
            values=self._theme_names(),
            state="readonly",
            width=30,
        )
        self.theme_combo.grid(row=0, column=0, sticky="ew")
        self.theme_combo.bind("<<ComboboxSelected>>", self._on_theme_selected)
        ttk.Label(theme_line, text="No.").grid(row=0, column=1, padx=(7, 3))
        ttk.Entry(theme_line, textvariable=self.theme_number_var, width=5, state="readonly").grid(row=0, column=2)

        ttk.Label(parent, text="Filter").grid(row=1, column=0, sticky="w", pady=(2, 4))
        filter_line = ttk.Frame(parent)
        filter_line.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(2, 4))
        filter_line.columnconfigure(0, weight=1)
        ttk.Entry(filter_line, textvariable=self.theme_filter_var).grid(row=0, column=0, sticky="ew")
        ttk.Button(filter_line, text="X", width=3, command=lambda: self.theme_filter_var.set("")).grid(
            row=0, column=1, padx=(5, 0)
        )
        self.theme_filter_var.trace_add("write", lambda *_: self._refresh_theme_filter())
        hint = ttk.Label(
            parent,
            text="Words narrow together: " + "  ".join(self._filter_keywords()),
            justify="left",
            wraplength=410,
        )
        hint.grid(row=2, column=0, columnspan=2, sticky="w", pady=(0, 2))
        self._auto_wrap(parent, hint)
        ttk.Button(parent, text="Make contact sheet (uses the filter)", command=self._make_contact_sheet).grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))

    def _filter_keywords(self):
        func = getattr(self.theme_module, "theme_filter_keywords", None) if self.theme_module else None
        if callable(func):
            try:
                words = tuple(str(v) for v in func())
                if words:
                    return words
            except Exception:
                pass
        return ("Light", "Dark", "Pastel", "Vivid", "High", "Earthy", "Tetradic", "Tyetradic",
                "Cool", "Warm", "Complementary")

    def _build_builder_tab(self, parent):
        parent.columnconfigure(1, weight=1)
        intro = ttk.Label(
            parent,
            text=("Make a theme from three choices. The live sample updates as you move the sliders. "
                  "Save keeps it as a 'My ...' theme that every application can use."),
            justify="left", wraplength=410,
        )
        intro.grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 6))

        self._builder_value_labels = {}

        def slider(row, label, var, low, high, key):
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=3)
            ttk.Scale(parent, from_=low, to=high, variable=var,
                      command=lambda _v: self._builder_changed()).grid(row=row, column=1, sticky="ew", padx=8)
            value = ttk.Label(parent, width=5, anchor="e")
            value.grid(row=row, column=2)
            self._builder_value_labels[key] = value

        slider(1, "Colour", self.builder_hue_var, 0, 359, "hue")
        self.builder_hue_strip = tk.Canvas(parent, height=8, highlightthickness=0, bd=0)
        self.builder_hue_strip.grid(row=2, column=1, sticky="ew", padx=8, pady=(0, 3))
        self.builder_hue_strip.bind("<Configure>", self._draw_hue_strip)
        slider(3, "Strength", self.builder_sat_var, 0, 100, "sat")
        slider(4, "Accent shift", self.builder_accent_var, -180, 180, "accent")

        ttk.Label(parent, text="Brightness").grid(row=5, column=0, sticky="w", pady=3)
        modes = ttk.Frame(parent)
        modes.grid(row=5, column=1, columnspan=2, sticky="w", padx=8)
        for text, value in (("Light", "light"), ("Medium", "medium"), ("Dark", "dark")):
            ttk.Radiobutton(modes, text=text, value=value, variable=self.builder_mode_var,
                            command=self._builder_changed).pack(side="left", padx=(0, 10))

        ttk.Label(parent, text="Name").grid(row=6, column=0, sticky="w", pady=(6, 3))
        ttk.Entry(parent, textvariable=self.builder_name_var).grid(row=6, column=1, columnspan=2, sticky="ew", padx=8, pady=(6, 3))
        buttons = ttk.Frame(parent)
        buttons.grid(row=7, column=0, columnspan=3, sticky="w", pady=(4, 0))
        ttk.Button(buttons, text="Save as my theme", command=self._save_builder_theme).pack(side="left")
        ttk.Button(buttons, text="Reset", command=self._reset_builder).pack(side="left", padx=(8, 0))
        status = ttk.Label(parent, textvariable=self.builder_status_var, justify="left", wraplength=410)
        status.grid(row=8, column=0, columnspan=3, sticky="w", pady=(6, 0))
        self._auto_wrap(parent, intro, status)
        self._update_builder_labels()

    def _draw_hue_strip(self, event=None):
        strip = getattr(self, "builder_hue_strip", None)
        if strip is None:
            return
        width = max(1, int(strip.winfo_width()))
        strip.delete("all")
        steps = 72
        for i in range(steps):
            r, g, b = colorsys.hsv_to_rgb(i / steps, 0.65, 0.95)
            colour = "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))
            strip.create_rectangle(i * width / steps, 0, (i + 1) * width / steps + 1, 8, fill=colour, outline="")

    def _builder_values(self):
        return (
            int(round(self.builder_hue_var.get())) % 360,
            int(round(self.builder_sat_var.get())),
            str(self.builder_mode_var.get() or "light"),
            int(round(self.builder_accent_var.get())),
        )

    def _update_builder_labels(self):
        if not getattr(self, "_builder_value_labels", None):
            return
        hue, sat, _mode, accent = self._builder_values()
        self._builder_value_labels["hue"].configure(text=str(hue))
        self._builder_value_labels["sat"].configure(text=str(sat))
        self._builder_value_labels["accent"].configure(text=f"{accent:+d}")

    def _builder_changed(self, *_args):
        self._update_builder_labels()
        build = getattr(self.theme_module, "build_palette", None) if self.theme_module else None
        if not callable(build):
            self.builder_status_var.set("This ui_theme does not include the palette builder.")
            return
        try:
            palette = dict(build(*self._builder_values()))
            finish = getattr(self.theme_module, "finish_palette", None)
            if callable(finish):
                palette = dict(finish(self.window, palette))
        except Exception as exc:
            self.builder_status_var.set(f"Could not build that palette: {exc}")
            return
        self._palette_override = palette
        self.builder_status_var.set("Previewing your colours. Not saved yet.")
        self.update_preview()

    def _reset_builder(self):
        self.builder_hue_var.set(210)
        self.builder_sat_var.set(60)
        self.builder_accent_var.set(0)
        self.builder_mode_var.set("light")
        self.builder_name_var.set("")
        self._update_builder_labels()
        self._palette_override = None
        self.builder_status_var.set("")
        self.update_preview()

    def _save_builder_theme(self):
        """Save the builder colours as a shared 'My ...' theme and select it."""
        save = getattr(self.theme_module, "save_custom_theme", None) if self.theme_module else None
        if not callable(save):
            self.builder_status_var.set("This ui_theme cannot save custom themes.")
            return None
        name = str(self.builder_name_var.get() or "").strip() or "Custom"
        final = save(name, *self._builder_values())
        if not final:
            self.builder_status_var.set("Could not save. Is the shared theme folder writable?")
            return None
        self._palette_override = None
        self._refresh_theme_filter()
        try:
            self.expert_theme_combo.configure(values=self._theme_names())
        except Exception:
            pass
        self.theme_var.set(self._normalize_theme(final))
        self._update_theme_number()
        self.builder_status_var.set(
            f"Saved as {final}. Other applications see it after they restart (filter: Custom)."
        )
        self.update_preview()
        return final

    def _theme_number(self, theme):
        mod = self.theme_module
        func = getattr(mod, "theme_number", None) if mod is not None else None
        if callable(func):
            try:
                number = int(func(theme))
                return number if number > 0 else ""
            except Exception:
                pass
        try:
            return self._theme_names().index(self._normalize_theme(theme)) + 1
        except Exception:
            return ""

    def _update_theme_number(self):
        if hasattr(self, "theme_number_var"):
            number = self._theme_number(self.theme_var.get())
            self.theme_number_var.set(
                f"{number:03d}" if isinstance(number, int) and number > 0 else str(number or "")
            )

    def _refresh_theme_filter(self):
        if not hasattr(self, "theme_combo"):
            return
        values = self._theme_names(self.theme_filter_var.get())
        try:
            self.theme_combo.configure(values=values)
        except Exception:
            pass
        self._update_theme_number()

    def _on_theme_selected(self, event=None):
        self._palette_override = None
        self.theme_var.set(self._normalize_theme(self.theme_var.get()))
        self._update_theme_number()
        self.update_preview()

    def _density_names(self):
        mod = self.theme_module
        names = ()
        if mod is not None:
            func = getattr(mod, "density_names", None)
            if callable(func):
                try:
                    names = tuple(str(v) for v in func())
                except Exception:
                    names = ()
            if not names:
                values = getattr(mod, "DENSITIES", None)
                if isinstance(values, dict) and values:
                    names = tuple(str(v) for v in values.keys())
        if not names:
            names = FALLBACK_DENSITIES
        merged = []
        for name in ("Ultra Compact",) + tuple(names):
            if name not in merged:
                merged.append(name)
        return tuple(merged)

    def _default_theme(self):
        return str(getattr(self.theme_module, "DEFAULT_THEME", "Graphite"))

    def _default_density(self):
        return str(getattr(self.theme_module, "DEFAULT_DENSITY", "Normal"))

    def _normalize_theme(self, value):
        func = getattr(self.theme_module, "normalize_theme_name", None) if self.theme_module else None
        if callable(func):
            try:
                return str(func(value))
            except Exception:
                pass
        value = str(value or "").strip()
        names = self._theme_names()
        return value if value in names else (names[0] if names else "Graphite")

    def _normalize_density(self, value):
        raw_value = str(value or "").strip()
        if raw_value.casefold() == "ultra compact":
            return "Ultra Compact"
        func = getattr(self.theme_module, "normalize_density_name", None) if self.theme_module else None
        if callable(func):
            try:
                return str(func(value))
            except Exception:
                pass
        value = str(value or "").strip().title()
        names = self._density_names()
        return value if value in names else (names[0] if names else "Normal")

    def _palette(self, theme, use_override=True):
        if use_override and self._palette_override is not None:
            return dict(self._palette_override)
        mod = self.theme_module
        if mod is not None:
            safe_func = getattr(mod, "theme_palette_safe", None)
            if callable(safe_func):
                try:
                    return dict(safe_func(self.window, theme))
                except Exception:
                    pass
            func = getattr(mod, "theme_palette", None)
            if callable(func):
                try:
                    return dict(func(theme))
                except Exception:
                    pass
            themes = getattr(mod, "THEMES", None)
            if isinstance(themes, dict) and theme in themes:
                return dict(themes[theme])
        return {
            "bg": "#edf4fb", "panel": "#d7e7f4", "field": "#ffffff", "fg": "#111111",
            "muted": "#5f6870", "selected": "#447aa6", "selected_hover": "#5e91bb",
            "selected_fg": "#ffffff", "border": "#9aabb7", "button_hover": "#c9ddea",
            "button_pressed": "#b7cfdf",
        }

    @staticmethod
    def _row_colours(c):
        """Return the (even, odd) Treeview row colours for a palette.

        ui_theme supplies explicit evenrow/oddrow values.  Older theme modules
        that do not fall back to field/panel so the preview still stripes.
        """
        even = c.get("evenrow") or c.get("field", "#ffffff")
        odd = c.get("oddrow") or c.get("panel", even)
        return even, odd

    def _configure_row_tags(self, tree, c):
        if tree is None:
            return
        even, odd = self._row_colours(c)
        try:
            tree.tag_configure("evenrow", background=even)
            tree.tag_configure("oddrow", background=odd)
        except Exception:
            pass

    def _density_palette(self, density):
        values = getattr(self.theme_module, "DENSITIES", None) if self.theme_module else None
        if isinstance(values, dict) and density in values:
            return dict(values[density])
        if density in FALLBACK_DENSITY_VALUES:
            return dict(FALLBACK_DENSITY_VALUES[density])
        return dict(FALLBACK_DENSITY_VALUES["Normal"])

    def _configure_preview_styles(self, c, d):
        style = ttk.Style(self.window)
        style.configure("UIChoicesSample.TFrame", background=c["bg"])
        style.configure("UIChoicesSample.TLabel", background=c["bg"], foreground=c["fg"])
        style.configure("UIChoicesSample.Title.TLabel", background=c["bg"], foreground=c["fg"], font=("TkDefaultFont", 12, "bold"))
        style.configure("UIChoicesSample.Muted.TLabel", background=c["bg"], foreground=c["muted"])
        style.configure(
            "UIChoicesSample.TButton", background=c["panel"], foreground=c["fg"],
            padding=d["button_padding"], relief="flat",
        )
        style.map(
            "UIChoicesSample.TButton",
            background=[("pressed", c["button_pressed"]), ("active", c["button_hover"])],
            foreground=[("active", c["fg"]), ("pressed", c["fg"])],
        )
        style.configure(
            "UIChoicesSample.TEntry", fieldbackground=c["field"], foreground=c["fg"],
            insertcolor=c["fg"], padding=d["entry_padding"],
        )
        style.configure(
            "UIChoicesSample.TCombobox", fieldbackground=c["field"], background=c["panel"],
            foreground=c["fg"], selectbackground=c["selected"], selectforeground=c["selected_fg"],
            arrowcolor=c["fg"],
        )
        style.map(
            "UIChoicesSample.TCombobox",
            fieldbackground=[("readonly", c["field"])],
            foreground=[("readonly", c["fg"])],
            background=[("readonly", c["panel"]), ("active", c["button_hover"])],
            arrowcolor=[("readonly", c["fg"])],
        )
        style.configure("UIChoicesSample.TCheckbutton", background=c["bg"], foreground=c["fg"])
        style.map(
            "UIChoicesSample.TCheckbutton",
            background=[("active", c["bg"])], foreground=[("active", c["fg"])],
        )
        style.configure("UIChoicesSample.TNotebook", background=c["bg"], borderwidth=0)
        style.configure(
            "UIChoicesSample.TNotebook.Tab", background=c["panel"], foreground=c["fg"],
            padding=d["tab_padding"], borderwidth=0,
        )
        style.map(
            "UIChoicesSample.TNotebook.Tab",
            background=[("selected", c["selected"]), ("active", c["button_hover"])],
            foreground=[("selected", c["selected_fg"]), ("active", c["fg"])],
            padding=[("selected", d["selected_tab_padding"]), ("!selected", d["tab_padding"])],
        )
        style.configure(
            "UIChoicesSample.Treeview", background=c["field"], fieldbackground=c["field"],
            foreground=c["fg"], rowheight=d["tree_rowheight"], borderwidth=0,
        )
        style.configure(
            "UIChoicesSample.Treeview.Heading", background=c["panel"], foreground=c["fg"],
            padding=d["tree_heading_padding"], borderwidth=0,
        )
        style.map(
            "UIChoicesSample.Treeview",
            background=[("selected", c["selected"])], foreground=[("selected", c["selected_fg"])],
        )
        self._configure_row_tags(getattr(self, "sample_tree", None), c)

    def _update_swatches(self, c):
        even, odd = self._row_colours(c)
        colours = (c["bg"], c["panel"], c["field"], c["selected"], even, odd, c["fg"])
        for canvas, colour in zip(self._swatch_canvases, colours):
            try:
                canvas.configure(background=colour, highlightbackground=c["border"])
                canvas.delete("all")
                # Text colour swatch gets a contrasting centre dot so near-white is visible.
                if canvas is self._swatch_canvases[-1]:
                    canvas.create_oval(25, 8, 37, 20, fill=c["fg"], outline=c["border"])
            except Exception:
                pass

    def _store_window_fields(self):
        try:
            width = max(700, int(self.window_width_var.get()))
            height = max(500, int(self.window_height_var.get()))
        except (TypeError, ValueError):
            width = int(self.config.get("window_width") or self.default_window[0])
            height = int(self.config.get("window_height") or self.default_window[1])
            self.window_width_var.set(str(width))
            self.window_height_var.set(str(height))
        self.config["window_width"] = width
        self.config["window_height"] = height

    def _apply_saved_window_size(self):
        try:
            width = max(700, int(self.config.get("window_width") or self.default_window[0]))
            height = max(500, int(self.config.get("window_height") or self.default_window[1]))
            self.window.geometry(f"{width}x{height}")
        except Exception:
            pass

    def _save_config(self):
        self._sync_gateway_identity()
        if not callable(self.save_callback):
            return True
        try:
            return self.save_callback(self.config)
        except TypeError:
            try:
                return self.save_callback()
            except Exception:
                return False
        except Exception:
            return False


ATTACH_ERRORS = []                 # details of any failed attach(), newest last


class _FallbackPanel(ttk.Frame):
    """Shown in place of UI Choices if it cannot start; the host application keeps working."""

    def __init__(self, parent, error, details="", config=None):
        super().__init__(parent)
        self.error = error
        self.details = details or f"{type(error).__name__}: {error}"
        self.config = config if isinstance(config, dict) else {}
        self.columnconfigure(0, weight=1)
        ttk.Label(self, text="UI Choices could not start", font=("TkDefaultFont", 12, "bold")).grid(
            row=0, column=0, sticky="w", padx=16, pady=(16, 4))
        ttk.Label(
            self, justify="left", wraplength=720,
            text=f"{type(error).__name__}: {error}\n\nThe application itself is not affected and "
                 "your saved settings were not changed.",
        ).grid(row=1, column=0, sticky="w", padx=16)
        ttk.Button(self, text="Copy details", command=self._copy_details).grid(
            row=2, column=0, sticky="w", padx=16, pady=10)

    def _copy_details(self):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.details)
        except Exception:
            pass

    # Quiet stand-ins so a host that calls the panel's public methods keeps working.
    def apply(self, *args, **kwargs):
        return False

    def save(self, *args, **kwargs):
        return False

    def refresh_from_config(self, *args, **kwargs):
        return None

    def capture_into_config(self, *args, **kwargs):
        return self.config

    def update_preview(self, *args, **kwargs):
        return None

    def restore_defaults(self, *args, **kwargs):
        return None


def attach(parent, **kwargs):
    """Attach the shared UI Choices component to an existing tab/frame.

    Never raises: if the panel cannot be built, a short notice is shown instead and the
    details are kept in ATTACH_ERRORS, so the host application always starts.
    """
    try:
        before = set(parent.winfo_children())
    except Exception:
        before = set()
    try:
        return UIChoicesPanel(parent, **kwargs)
    except Exception as exc:
        details = traceback.format_exc()
        ATTACH_ERRORS.append(details)
        try:
            sys.stderr.write("UI Choices could not start:\n" + details)
        except Exception:
            pass
        try:
            for child in set(parent.winfo_children()) - before:
                child.destroy()                      # remove the half-built panel
        except Exception:
            pass
        try:
            panel = _FallbackPanel(parent, exc, details, kwargs.get("config"))
            return panel
        except Exception:
            return None


class UIChoicesApplication:
    """Standalone manager for shared UI defaults, identity and Gateway access."""

    def __init__(self):
        self.config = load_global_config()                   # fail-safe: falls back, never raises
        self.config_path = global_config_path()
        selected_directory = _saved_config_directory()
        self._active_config_path = (selected_directory / _config_file_name()
                                    if selected_directory is not None and
                                    _same(self.config_path, selected_directory / _config_file_name()) and
                                    (selected_directory / _config_file_name()).is_file() else None)
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.title(self._base_title())
        width = _safe_int(self.config.get("window_width"), 1180, 700)
        height = _safe_int(self.config.get("window_height"), 760, 500)
        self.root.geometry(f"{width}x{height}")

        if _default_ui_theme is not None:
            try:
                _default_ui_theme.apply_theme(
                    self.root,
                    self.config.get("ui_theme_name", "Graphite"),
                    density=self.config.get("ui_density", "Normal"),
                )
            except Exception:
                pass
            try:
                _default_ui_theme.apply_app_icon(self.root, __file__)
            except Exception:
                pass

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)
        self.ui_choices_tab = ttk.Frame(self.notebook)
        self.config_tab = ttk.Frame(self.notebook)
        self.gateway_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.ui_choices_tab, text="UI Choices")
        self.notebook.add(self.config_tab, text="Config")
        self.notebook.add(self.gateway_tab, text="Gateway")

        # Standalone UI Choices owns its identity explicitly.  Do not let
        # runner/call-stack discovery replace the About/documentation identity.
        standalone_identity = {
            "app_file": __file__,
            "file_name": file_name,
            "app_name": APP_TITLE,
            "note": note,
            "guide_file": guide_file,
            "config_file": APP_CONFIG_FILE,
            "version": version,
            "app_self": self,
            "identity_locked": True,
        }
        self.ui_choices_controller = UIChoicesPanel(
            self.ui_choices_tab,
            window=self.root,
            config=self.config,
            save_callback=self.save_config,
            on_apply=self._on_ui_apply,
            embedded=False,
            host_context=standalone_identity,
            app_name=APP_TITLE,
            default_window=(1180, 760),
        )
        self._build_config_tab()
        self._build_gateway_tab()
        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._select_saved_tab()
        if self._current_tab() == "Gateway":
            self._ensure_gateway_tab()
        self._update_title()

        self._show_main_window()

    def _build_config_tab(self):
        tab = self.config_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)
        header = ttk.Frame(tab)
        header.grid(row=0, column=0, sticky="ew", padx=18, pady=(18, 12))
        header.columnconfigure(0, weight=1)
        ttk.Label(header, text="Shared UI Choices Configuration", font=("TkDefaultFont", 15, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Button(header, text="Save", command=self.apply_global_config).grid(row=0, column=1, sticky="e")
        config_book = ttk.Notebook(tab)
        config_book.grid(row=1, column=0, sticky="nsew", padx=18, pady=(0, 10))
        general = ttk.Frame(config_book, padding=12)
        gateway = ttk.Frame(config_book, padding=12)
        storage = ttk.Frame(config_book, padding=12)
        performance = ttk.Frame(config_book, padding=12)
        maintenance = ttk.Frame(config_book, padding=12)
        config_book.add(general, text="General")
        config_book.add(gateway, text="Gateway")
        config_book.add(storage, text="Storage")
        config_book.add(performance, text="Performance")
        config_book.add(maintenance, text="Maintenance")
        for page in (general, gateway, storage, performance, maintenance):
            page.columnconfigure(1, weight=1)

        startup = self.config.get("startup", {})
        about = self.config.get("about", {})
        gateway_config = self.config.get("gateway", {})
        storage_config = self.config.get("gateway_storage", {})
        behaviour = self.config.get("gateway_behaviour", {})
        performance_config = self.config.get("performance", {})

        self.guide_root_var = tk.StringVar(value=str(about.get("app_guide_root") or self.config.get("app_guide_root") or APP_GUIDE_ROOT))
        self.splash_seconds_var = tk.StringVar(
            value=f"{int(startup.get('splash_duration_ms', self.config.get('splash_duration_ms', 1000))) / 1000:g}"
        )
        self.splash_timeout_var = tk.StringVar(
            value=f"{int(startup.get('splash_timeout_ms', 6000)) / 1000:g}"
        )
        self.splash_height_var = tk.StringVar(value=str(startup.get("splash_height", 400)))
        self.app_json_root_var = tk.StringVar(value=str(about.get("app_json_root") or APP_JSON_ROOT))
        self.poster_root_var = tk.StringVar(value=str(about.get("poster_root", APP_GUIDE_POSTER_ROOT)))
        self.support_url_var = tk.StringVar(value=str(about.get("support_url", APP_SUPPORT_URL)))
        self.config_directory_var = tk.StringVar(value=str(_saved_config_directory() or Path.cwd()))
        ttk.Label(general, text="Config directory").grid(row=0, column=0, sticky="w", pady=5, padx=(0, 8))
        directory_controls = ttk.Frame(general)
        directory_controls.grid(row=0, column=1, sticky="ew", pady=5)
        directory_controls.columnconfigure(0, weight=1)
        ttk.Entry(directory_controls, textvariable=self.config_directory_var).grid(row=0, column=0, sticky="ew")
        ttk.Button(directory_controls, text="Current Dir", command=self._use_current_config_directory).grid(
            row=0, column=1, padx=(8, 0))
        ttk.Button(directory_controls, text="Browse", command=self._browse_config_directory).grid(
            row=0, column=2, padx=(8, 0))
        general_fields = (
            ("Poster / About web-link root", self.guide_root_var),
            ("Application JSON root", self.app_json_root_var),
            ("Poster root", self.poster_root_var),
            ("Support URL", self.support_url_var),
            ("Splash minimum time in seconds", self.splash_seconds_var),
            ("Splash safety timeout in seconds", self.splash_timeout_var),
            ("Splash height", self.splash_height_var),
        )
        for row, (label, variable) in enumerate(general_fields, start=1):
            ttk.Label(general, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 8))
            ttk.Entry(general, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=5)

        self.catalogue_mode_var = tk.StringVar(value=str(gateway_config.get("active_catalogue_mode", "developer")))
        self.recent_limit_var = tk.StringVar(value=str(behaviour.get("recent_limit", 10)))
        ttk.Label(gateway, text="Catalogue mode").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Combobox(gateway, textvariable=self.catalogue_mode_var, values=("user", "developer"), state="readonly", width=18).grid(row=0, column=1, sticky="w", pady=5)
        ttk.Label(gateway, text="Recent item limit").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(gateway, textvariable=self.recent_limit_var, width=12).grid(row=1, column=1, sticky="w", pady=5)
        self.double_click_var = tk.BooleanVar(value=bool(behaviour.get("double_click_launch", True)))
        self.hide_sets_var = tk.BooleanVar(value=bool(behaviour.get("hide_sets_by_default", True)))
        ttk.Checkbutton(gateway, text="Double-click to launch", variable=self.double_click_var).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Checkbutton(gateway, text="Hide new Sets by default", variable=self.hide_sets_var).grid(row=3, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(
            gateway,
            text="Gateway catalogue, state and activity are stored in MongoDB. gateway.json is generated from MongoDB for local read-only consumers.",
            wraplength=760,
            justify="left",
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 0))

        self.mongo_uri_var = tk.StringVar(value=str(storage_config.get("mongo_uri", DEFAULT_MONGO_URI)))
        self.mongo_database_var = tk.StringVar(value=str(storage_config.get("mongo_database", "code")))
        self.mongo_entries_var = tk.StringVar(value=str(storage_config.get("mongo_entries_collection", "gateway_entries")))
        self.mongo_activity_var = tk.StringVar(value=str(storage_config.get("mongo_activity_collection", "gateway_activity")))
        for row, (label, variable) in enumerate((
            ("MongoDB URI", self.mongo_uri_var),
            ("MongoDB database", self.mongo_database_var),
            ("Entries collection", self.mongo_entries_var),
            ("Activity collection", self.mongo_activity_var),
        ), start=0):
            ttk.Label(storage, text=label).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 8))
            ttk.Entry(storage, textvariable=variable).grid(row=row, column=1, sticky="ew", pady=5)
        ttk.Label(
            storage,
            text=(
                f"MongoDB URI example: {MONGO_URI_EXAMPLE}\n"
                "Gateway records are stored in the Entries collection. Activity events are stored "
                "separately in the Activity collection, both inside the selected MongoDB database."
            ),
            wraplength=760,
            justify="left",
        ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))

        self.lazy_tabs_var = tk.BooleanVar(value=bool(performance_config.get("lazy_optional_tabs", True)))
        self.load_sets_var = tk.BooleanVar(value=bool(performance_config.get("load_sets_when_selected", True)))
        self.scan_details_var = tk.BooleanVar(value=bool(performance_config.get("scan_details_when_selected", True)))
        self.action_limit_var = tk.StringVar(value=str(performance_config.get("action_history_limit", 1000)))
        ttk.Checkbutton(performance, text="Load optional tabs only when selected", variable=self.lazy_tabs_var).grid(row=0, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Checkbutton(performance, text="Load Sets when selected", variable=self.load_sets_var).grid(row=1, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Checkbutton(performance, text="Scan Details when selected", variable=self.scan_details_var).grid(row=2, column=0, columnspan=2, sticky="w", pady=5)
        ttk.Label(performance, text="Action-history limit").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Entry(performance, textvariable=self.action_limit_var, width=12).grid(row=3, column=1, sticky="w", pady=5)

        ttk.Button(maintenance, text="Reset Run Counts and Recent Runs", command=self.reset_run_history).grid(row=0, column=0, sticky="w", pady=5)
        ttk.Button(maintenance, text="Clear Recent Searches", command=self.clear_search_history).grid(row=1, column=0, sticky="w", pady=5)
        self.maintenance_status_var = tk.StringVar(value="")
        ttk.Label(maintenance, textvariable=self.maintenance_status_var).grid(row=2, column=0, columnspan=2, sticky="w", pady=(10, 0))

        actions = ttk.Frame(tab)
        actions.grid(row=2, column=0, sticky="ew", padx=18, pady=(0, 8))
        self.config_file_status_var = tk.StringVar(
            value=f"Global configuration file: {self.config_path}\nThe new splash time applies at the next application launch."
        )
        ttk.Label(actions, textvariable=self.config_file_status_var, justify="left").pack(side="left")

    def _use_current_config_directory(self):
        self.config_directory_var.set(str(Path.cwd()))

    def _browse_config_directory(self):
        directory = filedialog.askdirectory(
            parent=self.root, initialdir=self.config_directory_var.get() or str(Path.cwd()),
            title="Choose configuration directory",
        )
        if directory:
            self.config_directory_var.set(directory)

    def _build_gateway_tab(self):
        self.gateway_controller = None
        self._gateway_tab_built = False
        ttk.Label(self.gateway_tab, text="Gateway loads when this tab is selected", padding=14).pack(anchor="nw")

    def _ensure_gateway_tab(self):
        if self._gateway_tab_built:
            return
        self._gateway_tab_built = True
        for child in self.gateway_tab.winfo_children():
            child.destroy()
        if GatewayController is None:
            ttk.Label(self.gateway_tab, text="Gateway controller is not available").pack(padx=12, pady=12)
            return
        self.gateway_controller = GatewayController(
            self.gateway_tab,
            APP_TITLE,
            status_callback=self._gateway_status,
        )

    def apply_global_config(self):
        config_directory = Path(self.config_directory_var.get().strip()).expanduser().resolve()
        if not config_directory.is_dir():
            messagebox.showerror("Config", "Select an existing configuration directory", parent=self.root)
            return False
        guide_root = _relative_local_directory(self.guide_root_var.get().strip() or APP_GUIDE_ROOT, config_directory)
        try:
            seconds = float(self.splash_seconds_var.get().strip())
            timeout_seconds = float(self.splash_timeout_var.get().strip())
            splash_height = max(80, int(self.splash_height_var.get().strip()))
            recent_limit = max(1, int(self.recent_limit_var.get().strip()))
            action_limit = max(0, int(self.action_limit_var.get().strip()))
            if seconds < 0 or timeout_seconds < 0:
                raise ValueError
        except Exception:
            messagebox.showerror("Config", "Splash times, height and limits must be valid positive numbers", parent=self.root)
            return False
        if timeout_seconds < seconds:
            messagebox.showerror("Config", "Splash safety timeout must not be shorter than the minimum time", parent=self.root)
            return False
        mongo_uri = self.mongo_uri_var.get().strip()
        mongo_database = self.mongo_database_var.get().strip()
        mongo_entries = self.mongo_entries_var.get().strip()
        mongo_activity = self.mongo_activity_var.get().strip()
        if not mongo_uri.startswith(("mongodb://", "mongodb+srv://")):
            messagebox.showerror(
                "Config",
                f"MongoDB URI must start with mongodb:// or mongodb+srv://\n\nExample: {MONGO_URI_EXAMPLE}",
                parent=self.root,
            )
            return False
        if not all((mongo_database, mongo_entries, mongo_activity)):
            messagebox.showerror(
                "Config",
                "MongoDB database and collection names must not be empty",
                parent=self.root,
            )
            return False
        self.config["app_guide_root"] = guide_root.rstrip("/") + "/" if guide_root else "./"
        self.config["splash_duration_ms"] = int(round(seconds * 1000))
        self.config["startup"] = {
            "splash_duration_ms": self.config["splash_duration_ms"],
            "splash_timeout_ms": int(round(timeout_seconds * 1000)),
            "splash_height": splash_height,
            "preload_gateway": True,
        }
        self.config["about"] = {
            "app_guide_root": self.config["app_guide_root"],
            "app_json_root": _relative_local_directory(self.app_json_root_var.get(), config_directory),
            "poster_root": _relative_local_directory(self.poster_root_var.get(), config_directory),
            "fallback_poster": str((self.config.get("about", {}) or {}).get("fallback_poster") or "mrBmulti.png"),
            "support_url": self.support_url_var.get().strip() or APP_SUPPORT_URL,
        }
        self.config["gateway"] = {
            "active_catalogue_mode": self.catalogue_mode_var.get().strip() or "developer",
        }
        self.config["gateway_storage"] = {
            "catalogue_backend": "mongo",
            "mongo_uri": mongo_uri,
            "mongo_database": mongo_database,
            "mongo_entries_collection": mongo_entries,
            "mongo_activity_collection": mongo_activity,
        }
        old_behaviour = self.config.get("gateway_behaviour", {}) or {}
        self.config["gateway_behaviour"] = {
            "double_click_launch": bool(self.double_click_var.get()),
            "hide_sets_by_default": bool(self.hide_sets_var.get()),
            "recent_limit": recent_limit,
            "overwrite_directory": _relative_local_directory(old_behaviour.get("overwrite_directory", ""), config_directory),
            "overwrite_history_directory": _relative_local_directory(old_behaviour.get("overwrite_history_directory", ""), config_directory),
        }
        self.config["performance"] = {
            "lazy_optional_tabs": bool(self.lazy_tabs_var.get()),
            "load_sets_when_selected": bool(self.load_sets_var.get()),
            "scan_details_when_selected": bool(self.scan_details_var.get()),
            "action_history_limit": action_limit,
        }
        self.guide_root_var.set(self.config["app_guide_root"])
        self.app_json_root_var.set(self.config["about"]["app_json_root"])
        self.poster_root_var.set(self.config["about"]["poster_root"])
        self.splash_seconds_var.set(f"{seconds:g}")
        self.splash_timeout_var.set(f"{timeout_seconds:g}")
        self.ui_choices_controller.global_config = self.config
        self.ui_choices_controller.refresh_identity()
        previous_path = self._active_config_path
        self._active_config_path = config_directory / _config_file_name()
        if not self.save_config():
            failed_path = self._active_config_path
            self._active_config_path = previous_path
            messagebox.showerror("Config", f"Could not save:\n{failed_path}", parent=self.root)
            return False
        if not _save_config_directory(config_directory):
            messagebox.showerror("Config", "Settings saved, but the Config directory could not be remembered", parent=self.root)
            return False
        self.ui_choices_controller.refresh_identity()
        if self.gateway_controller is not None:
            self.gateway_controller.refresh()
        return True

    def _update_activity(self, reset_runs=False, clear_searches=False):
        try:
            from gateway_controller import open_gateway_mongo
            client, entries, activity = open_gateway_mongo()
            try:
                if reset_runs:
                    entries.update_many({}, {"$set": {"run_count": 0, "last_run": ""}})
                    activity.delete_many({"event": "run"})
                if clear_searches:
                    activity.delete_many({"event": "search"})
            finally:
                client.close()
            if self.gateway_controller is not None:
                self.gateway_controller.refresh()
            return True
        except Exception as exc:
            messagebox.showerror("Gateway maintenance", str(exc), parent=self.root)
            return False

    def reset_run_history(self):
        if not messagebox.askyesno("Gateway maintenance", "Reset all run counts and recent runs?", parent=self.root):
            return
        if self._update_activity(reset_runs=True):
            self.maintenance_status_var.set("Run counts and recent runs reset")

    def clear_search_history(self):
        if not messagebox.askyesno("Gateway maintenance", "Clear all recent searches?", parent=self.root):
            return
        if self._update_activity(clear_searches=True):
            self.maintenance_status_var.set("Recent searches cleared")

    def _on_ui_apply(self, *_args):
        self._update_title()

    def _base_title(self):
        return str(self.config.get("window_title") or APP_TITLE).strip() or APP_TITLE

    def _current_tab(self):
        try:
            return str(self.notebook.tab(self.notebook.select(), "text") or "")
        except Exception:
            return ""

    def _update_title(self):
        title = self._base_title()
        tab = self._current_tab()
        self.root.title(f"{title} — {tab}" if tab else title)

    def _gateway_status(self, text):
        self.root.title(f"{self._base_title()} — Gateway — {text}")

    def _on_tab_changed(self, _event=None):
        self.config["last_tab"] = self._current_tab()
        if self.config["last_tab"] == "Gateway":
            self._ensure_gateway_tab()
        self._update_title()
        self.save_config()

    def _select_saved_tab(self):
        saved = str(self.config.get("last_tab") or "UI Choices")
        for tab_id in self.notebook.tabs():
            if self.notebook.tab(tab_id, "text") == saved:
                self.notebook.select(tab_id)
                return
        self.notebook.select(self.ui_choices_tab)

    def _show_main_window(self):
        try:
            if self.root.winfo_exists():
                self.root.deiconify()
        except Exception:
            pass

    def save_config(self, *_args):
        self.config["last_tab"] = self._current_tab()
        try:
            self.config["window_width"] = max(700, self.root.winfo_width())
            self.config["window_height"] = max(500, self.root.winfo_height())
        except Exception:
            pass
        saved = save_global_config(self.config, path=self._active_config_path)
        self.config_path = self._active_config_path or global_config_path()
        if saved and hasattr(self, "config_file_status_var"):
            self.config_file_status_var.set(
                f"Global configuration file: {self.config_path}\nThe new splash time applies at the next application launch."
            )
        return saved

    def on_close(self):
        self.save_config()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


def process():
    splash(__file__, data={})
    UIChoicesApplication().run()


def main():
    process()


if __name__ == "__main__":
    main()