# gateway_controller.py
# from __future__ import annotations
from pathlib import Path
import sys

x_path = Path(r"X:\cc_lib")
if x_path.is_dir() and str(x_path) not in sys.path:
    sys.path.append(str(x_path))
    
shared_path = Path(__file__).resolve().parent.parent
if str(shared_path) not in sys.path:
    sys.path.insert(0, str(shared_path))


# -*- coding: utf-8 -*-

version = "35"
named = "Flexable general Launcher with details"
project = "Util"
description = "Gateway Menu Cards"

further = """
Gateway - a small, self-contained launcher-card panel with Add by Drag.

Embed it in a Tk host:

    from gateway_controller import GatewayController
    GatewayController(parent_frame, app_title="My App", status_callback=status_var.set)

- Shows launcher cards (name, icon, type, folder, file name) in a scrolling grid.
- Add by Drag: drop files, folders or http(s) links anywhere on the panel.
  (Add... / Link... buttons are the fallback when drag-and-drop is unavailable.)
- Double-click a card to launch it. Each card has an X to remove it.
- A Recent list (on the Add/Link line) shows the last launched apps with the time; pick one to launch it.
- Right-click a card: Open, Rename, Project, Description, Remove.
- Cards are coloured from the host app's theme and numbered (small number before the type).
- Each card has a fixed-width icon column (cards without an icon keep the blank space), so the
  text always starts in the same place.  Hover the icon to see the card's description in a
  tooltip; it closes when the mouse leaves the icon.  (The full JSON record is in the details.)
- An All tab shows every card; each project is its own sub-tab (set a card's project in the
  right-click menu -> Project...).
- Click a card to show its description and every field of its JSON record in a details
  area below, with links to open the file, its folder and the JSON store. For .py files an
  Inspect page (plain text parse, no ast) and a Source page are added.
- Search box and sort.
- Every card has a description field (empty when there is none).  For a .py card whose description
  is empty, Gateway reads the file (plain text, no ast) and copies the text of its module-level
  description line (quoted or triple-quoted), if it has one, into the card.
- Edit JSON tab in the details area: the selected card's record as editable JSON.  Save (Ctrl+S)
  checks it is a valid JSON object, stores it, and refreshes the card; Revert reloads it.
- A status strip along the bottom of the panel announces every action and its completion
  (with the time), plus lock state, sort, drag-drop availability and missing-file count.
  Click it to open the status log.  It works in any host: status_callback (if given) still
  receives the messages, and status_bar=False hides the strip (standalone mode does this,
  because it has its own status line).

Its cards are the records of gateway.json, found beside this program, or in the directory above
it (in that order; the working directory the OS supplies is not used).  If a development file (gateway.devel.json,
or the name set in Config) is found in those places it is used instead, until that search is
switched off in Config.  A record's path may be relative to that folder.  Fields this
Gateway does not know are left exactly as other tools (the compiler, the Icon Manager) wrote them.
When unlocked, a small file bar shows the gateway file in use and lets you switch between App mode
(gateway.json) and Developer mode (the development file), pick a file from the recent-files list,
Choose... a file anywhere (it is remembered and kept in the Config file), or go back to Auto (the
lookup above).  The same controls are in the Config window / Config tab.
Optional: tkinterdnd2 (drag-and-drop), Pillow (icons).
"""

import copy
import json
import re
import os
import shutil
import subprocess

import textwrap
import threading
import time
import tkinter as tk
import webbrowser
from datetime import datetime

from tkinter import filedialog, messagebox, simpledialog, ttk
from urllib.parse import unquote, urlsplit


try:
    import cpc_ui_theme as ui_theme
except Exception:
    ui_theme = None
try:
    import cpc_ui_state as ui_state
except Exception:
    ui_state = None
try:
    import cpc_ui_choices as ui_choices
except Exception:
    ui_choices = None


from cpc_ui_theme import app_dir, app_stem

try:
    from tkinterdnd2 import DND_FILES, DND_TEXT
except Exception:
    DND_FILES = DND_TEXT = None

try:
    from PIL import Image, ImageTk
except Exception:
    Image = ImageTk = None

STORE_NAME = "gateway.json"
DEV_NAME = "gateway.devel.json"   # development card store; used first when found (name set in Config)
DEV_SEARCH = True                 # look for DEV_NAME before STORE_NAME; switched off in Config
STORE_FILE = ""                   # gateway file chosen by the user ("" = automatic lookup); set in the unlocked file bar / Config
RECENT_FILES_LIMIT = 10           # gateway files kept in the recent-files list
SORTS = ("Manual", "Name", "Recent", "Most used")
CARD_MIN_WIDTH = 280
RECENT_LIMIT = 15
CARD_BATCH = 24      # cards built per UI tick so the window stays responsive
RESCAN_SECONDS = 60  # how often file checks are repeated when the panel is shown again
UNSORTED = "Unsorted"
ALL_KEY = "*all*"
INSPECT_FIELDS = ("description", "version", "named", "notes", "further")
PY_SUFFIXES = (".py", ".pyw")
INSPECT_MAX_PER_FIELD = 10
_FIELD_RE = re.compile(r"^\s*(?:#+\s*)?(?:__)?(description|version|named|notes|further)(?:__)?\s*[:=]\s*(.*)$", re.I)
_IMPORT_RE = re.compile(r"^\s*(?:import\s+\S|from\s+\S+\s+import\b)")
_TRIPLE_RE = re.compile("\"\"\"|'''")
ICON_SIZE = 48          # icon box: every card reserves this width, so text always starts at the same x


# ---------------------------------------------------------------- helpers
def is_link(text) -> bool:
    return str(text or "").strip().lower().startswith(("http://", "https://"))


_WINDOWS_PATH = re.compile(r"^(?:[A-Za-z]:[\\/]|[\\/]{2})")   # C:\ or C:/ or a \\server\share path


def store_text(target) -> str:
    """Path text as kept in the JSON store: forward slashes, links unchanged.

    JSON has no raw string, so every backslash is written as \\ (and a network path's two
    leading backslashes as four).  Windows accepts forward slashes everywhere, so the
    store keeps them: \\\\192.168.1.10\\shared\\x.py is stored as //192.168.1.10/shared/x.py.
    Path() and os.path turn them back into native separators when the path is used.
    """
    text = str(target or "").strip()
    if not text or is_link(text):
        return text
    if _WINDOWS_PATH.match(text) or (os.name == "nt" and "\\" in text):
        text = text.replace("\\", "/")
    return re.sub(r"(?<=[^/])/{2,}", "/", text)      # C:\\shared\\x (doubled) -> C:/shared/x; a leading // stays


def native_text(target) -> str:
    """Path text for APIs that want native separators (os.startfile, explorer). Links unchanged."""
    text = str(target or "").strip()
    if not text or is_link(text):
        return text
    return str(Path(text)) if os.name == "nt" else text


def path_key(text) -> str:
    """Case-insensitive identity key for a path or link (same for / and \\ spellings)."""
    text = store_text(text)
    if is_link(text):
        return text.casefold()
    try:
        return os.path.normcase(os.path.abspath(os.path.expanduser(text))).casefold()
    except Exception:
        return text.casefold()


def entry_type(target, is_dir=None) -> str:
    """Type label from the name only (no disk access); is_dir comes from the background check."""
    target = str(target or "")
    if is_link(target):
        return "LINK"
    if is_dir:
        return "FOLDER"
    return Path(target).suffix.lstrip(".").upper() or "FILE"


def resolve_target(text, base) -> str:
    """Working path of a record: a relative path is taken from the folder holding gateway.json."""
    text = store_text(text)
    if not text or is_link(text) or _WINDOWS_PATH.match(text) or text.startswith("/"):
        return text
    return store_text(str(Path(base) / text))


def store_target(path, base) -> str:
    """Text kept in gateway.json for a new target: relative to gateway.json's folder when inside it."""
    text = store_text(path)
    if not text or is_link(text):
        return text
    try:
        return Path(text).resolve().relative_to(Path(base).resolve()).as_posix()
    except Exception:
        return text


def _record_keys(record, base) -> set:
    """What identifies a record: its id, its path and its source path."""
    keys = set()
    gid = str(record.get("gateway_id") or "").strip()
    if gid:
        keys.add("id:" + gid)
    for field in ("app_full_path", "source_py"):
        text = str(record.get(field) or "").strip()
        if text:
            keys.add("path:" + path_key(resolve_target(text, base)))
    return keys


_DEV_SET = False   # True once the development-file options have been set or loaded


def _module_dev_config():
    """(config dict, save function) for the development-file options of an embedded Gateway.  They
    are kept in gateway_controller.json beside this module; only dev_search and dev_name are
    written, any other key in that file is left as it is."""
    path = Path(__file__).resolve().with_suffix(".json")
    config = _read_config(path)

    def save():
        data = {}
        try:
            if path.is_file():
                loaded = json.loads(path.read_text(encoding="utf-8"))
                data = loaded if isinstance(loaded, dict) else {}
        except Exception:
            data = {}
        data["dev_search"] = bool(config.get("dev_search", True))
        data["dev_name"] = _dev_file_name(config.get("dev_name"))
        data["gateway_file"] = str(config.get("gateway_file") or "")
        data["gateway_recent"] = list(config.get("gateway_recent") or [])
        return _write_config(path, data)

    return config, save


def _load_dev_options_once():
    """Use the saved development-file options unless they were already set (standalone mode sets them)."""
    if _DEV_SET:
        return
    config, _save = _module_dev_config()
    set_dev_options(config.get("dev_search", True), config.get("dev_name"))
    set_store_file(config.get("gateway_file"))


def _dev_file_name(text) -> str:
    """Only a file NAME is kept (any folder part is dropped); empty falls back to the default."""
    name = re.split(r"[\\/]", str(text or "").strip())[-1].strip()
    return name or "gateway.devel.json"


def set_dev_options(search=None, name=None):
    """Set the development-file search (on/off) and the file NAME looked for."""
    global DEV_SEARCH, DEV_NAME, _DEV_SET
    _DEV_SET = True
    if search is not None:
        DEV_SEARCH = bool(search)
    if name is not None:
        DEV_NAME = _dev_file_name(name)


_PIN_PROBLEM = ""   # set when the chosen gateway file cannot be found; the panel shows it as an alert, then clears it


def set_store_file(path=None):
    """Set the gateway file to use ("" or None = the automatic lookup: App / Developer mode)."""
    global STORE_FILE
    text = str(path or "").strip()
    STORE_FILE = str(Path(text).expanduser()) if text else ""


def _pinned_store():
    """The chosen gateway file as a Path when it exists, else None (a missing one sets _PIN_PROBLEM)."""
    global _PIN_PROBLEM
    if not STORE_FILE:
        return None
    path = Path(STORE_FILE)
    if path.is_file():
        return path
    _PIN_PROBLEM = (f"The chosen gateway file was not found:\n\n  {path}\n\n"
                    "The automatic lookup is used until it is found again.\n"
                    "(Use Auto in the file bar to forget the chosen file.)")
    return None


def _is_dev_file(path) -> bool:
    name = Path(path).name.casefold()
    return name == _dev_file_name(DEV_NAME).casefold() and name != STORE_NAME.casefold()


def remember_file(config, path) -> bool:
    """Put `path` first in config["gateway_recent"] (a new list each time).  True if the list changed."""
    text = str(path or "").strip()
    if not text:
        return False
    old = [str(x) for x in (config.get("gateway_recent") or []) if str(x).strip()]
    new = [text] + [x for x in old if path_key(x) != path_key(text)]
    new = new[:RECENT_FILES_LIMIT]
    if new == old:
        return False
    config["gateway_recent"] = new
    return True


def recent_files(config) -> list:
    return [str(x) for x in (config.get("gateway_recent") or []) if str(x).strip()]


def apply_mode(config, save, developer):
    """App mode (developer=False): gateway.json.  Developer mode: the development file when found."""
    config["dev_search"] = bool(developer)
    set_dev_options(search=bool(developer))
    save()


def _program_dir() -> Path:
    """The folder beside the running app (never the OS-supplied working directory)."""
    try:
        return Path(app_dir())
    except Exception:
        return Path(__file__).resolve().parent


def _store_dirs() -> list:
    """Where card stores are looked for, in order: the folder beside the running app, then the
    folder above it.  The working directory the OS happens to supply is not used."""
    here = _program_dir()
    dirs = [here, here.parent]
    seen, ordered = set(), []
    for folder in dirs:
        key = path_key(str(folder))
        if key not in seen:
            seen.add(key)
            ordered.append(folder)
    return ordered


def _search_name(name):
    """The first existing file called `name` in the search folders, or None."""
    for folder in _store_dirs():
        candidate = folder / name
        if candidate.is_file():
            return candidate
    return None


def find_store(search_dev=None, dev_name=None):
    """(path, is_development).  The development file wins when its search is on and it is found
    beside the running app or in the folder above it; otherwise gateway.json is looked for in the
    same two places (a new one is placed beside the app)."""
    if search_dev is None and dev_name is None:
        _load_dev_options_once()
        pinned = _pinned_store()          # a file chosen in the file bar / Config wins over the lookup
        if pinned is not None:
            return pinned, _is_dev_file(pinned)
    search = DEV_SEARCH if search_dev is None else bool(search_dev)
    name = _dev_file_name(DEV_NAME if dev_name is None else dev_name)
    if search and name.casefold() != STORE_NAME.casefold():
        found = _search_name(name)
        if found is not None:
            return found, True
    found = _search_name(STORE_NAME)
    return (found if found is not None else _program_dir() / STORE_NAME), False


def default_store() -> Path:
    """The card store in use: the development file when it is found (and its search is on),
    otherwise gateway.json beside the running app, or in the folder above it."""
    return find_store()[0]


def read_store(path):
    """gateway.json as (apps, settings, other top-level keys).  Raises if the file is damaged."""
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if isinstance(data, dict):
        apps = data.get("apps", [])
        settings = data.get("settings") if isinstance(data.get("settings"), dict) else {}
        top = {k: v for k, v in data.items() if k not in ("apps", "settings")}
    else:
        apps, settings, top = data, {}, {}
    return ([a for a in apps if isinstance(a, dict)] if isinstance(apps, list) else []), settings, top


def write_store(path, payload):
    """Write gateway.json atomically, keeping the previous file as gateway.json.bak."""
    path = Path(path)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    if path.is_file():
        shutil.copy2(path, path.with_name(path.name + ".bak"))
    os.replace(temp, path)


def merge_records(ours, origin, disk, base) -> bool:
    """Fold what other tools wrote to gateway.json into `ours`, in place.  True if anything changed.

    `origin` holds a copy of each of our records as last read or saved.  Field by field, what this
    Gateway changed wins and everything else comes from disk (another tool may have updated it);
    records another tool added are appended; records removed here stay removed.
    """
    changed, used, known = False, set(), set()
    for before in origin.values():
        known |= _record_keys(before, base)

    def find(keys):
        for index, record in enumerate(disk):
            if index not in used and keys & _record_keys(record, base):
                return index
        return None

    for rec in ours:
        before = origin.get(id(rec))
        index = find(_record_keys(rec, base) | (_record_keys(before, base) if before else set()))
        if index is None:
            continue
        used.add(index)
        merged = dict(disk[index])
        for key in (set(rec) | set(before)) if before is not None else ():
            if rec.get(key) != before.get(key):          # a field we changed
                if key in rec:
                    merged[key] = rec[key]
                else:
                    merged.pop(key, None)
        if merged != rec:
            rec.clear()
            rec.update(merged)
            changed = True
    for index, record in enumerate(disk):
        if index not in used and not (_record_keys(record, base) & known):
            ours.append(dict(record))
            changed = True
    return changed


def locate_stores(dev_name=None):
    """(gateway.json path, development file path), wherever each one is found.  One that does not
    exist yet is placed beside the other (or beside the running app when neither exists)."""
    if dev_name is None:
        _load_dev_options_once()
    name = _dev_file_name(DEV_NAME if dev_name is None else dev_name)
    gateway, dev = _search_name(STORE_NAME), _search_name(name)
    anchor = (gateway or dev or _program_dir() / STORE_NAME).parent
    return (gateway or anchor / STORE_NAME), (dev or anchor / name)


def _convert_record(record, src_base, dst_base):
    """Copy of a record whose relative paths are re-based from the source folder to the target's."""
    rec = copy.deepcopy(record)
    for field in ("app_full_path", "source_py"):
        text = str(rec.get(field) or "").strip()
        if text:
            rec[field] = store_target(resolve_target(text, src_base), dst_base)
    return rec


def _path_index(record, base) -> str:
    """The unique index of a record: its exe / py / file / link path (gateway_id only if it has no path)."""
    text = str(record.get("app_full_path") or "").strip()
    if text:
        return "path:" + path_key(resolve_target(text, base))
    gid = str(record.get("gateway_id") or "").strip()
    return "id:" + gid if gid else ""


def copy_store(source, target, mode="update") -> dict:
    """Copy the cards and settings of one store file into another, whichever files they are.

    update    - a source card whose path matches a target card updates that card's fields, a card not
                in the target is added, target cards that are not in the source are left alone;
                settings and other top-level keys are updated the same way.
    overwrite - the target's cards, settings and other keys are replaced by the source's.
    Raises (writing nothing) if the source cannot be read, or if an update target is damaged."""
    source, target = Path(source), Path(target)
    src_apps, src_settings, src_top = read_store(source)
    src_base, dst_base = source.parent, target.parent
    converted = [_convert_record(a, src_base, dst_base) for a in src_apps]
    if mode == "overwrite":
        write_store(target, {"apps": converted, "settings": dict(src_settings), **src_top})
        return {"added": len(converted), "updated": 0, "unchanged": 0, "kept": 0}
    if target.is_file():
        dst_apps, dst_settings, dst_top = read_store(target)
    else:
        dst_apps, dst_settings, dst_top = [], {}, {}
    index = {}
    for position, rec in enumerate(dst_apps):
        key = _path_index(rec, dst_base)
        if key and key not in index:
            index[key] = position
    added = updated = unchanged = 0
    for rec in converted:
        key = _path_index(rec, dst_base)
        position = index.get(key) if key else None
        if position is None:
            if not key and rec in dst_apps:
                unchanged += 1
                continue
            if key:
                index[key] = len(dst_apps)
            dst_apps.append(rec)
            added += 1
            continue
        merged = dict(dst_apps[position])
        merged.update(rec)
        if merged != dst_apps[position]:
            dst_apps[position] = merged
            updated += 1
        else:
            unchanged += 1
    dst_settings.update(src_settings)
    dst_top.update(src_top)
    write_store(target, {"apps": dst_apps, "settings": dst_settings, **dst_top})
    return {"added": added, "updated": updated, "unchanged": unchanged,
            "kept": len(dst_apps) - added - updated - unchanged}


def update_gateway_identity_record(app_source, application_identity="", window_title="",
                                   version="", purpose_note="", store_path=None):
    """Publish an app's identity to its record in gateway.json.  True when the record was found."""
    path = Path(store_path) if store_path else default_store()
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        apps = data.get("apps") if isinstance(data, dict) else None
        wanted = "path:" + path_key(app_source) if app_source else ""
        record = next((r for r in apps or []
                       if isinstance(r, dict) and wanted in _record_keys(r, path.parent)), None)
        if record is None:
            return False
        values = {
            "application_identity": application_identity, "window_title": window_title,
            "version": version, "purpose_note": purpose_note,
        }
        changed = False
        for field, value in values.items():
            value = str(value or "").strip()
            if value and record.get(field) != value:
                record[field] = value
                changed = True
        if changed:
            write_store(path, data)
        return True
    except Exception:
        return False


def contrast_fg(background) -> str:
    try:
        v = background.lstrip("#")
        if len(v) == 3:
            v = "".join(c * 2 for c in v)
        r, g, b = (int(v[i:i + 2], 16) for i in (0, 2, 4))
        return "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 170 else "#ffffff"
    except Exception:
        return "#ffffff"


def _clean_value(text) -> str:
    t = str(text).strip().rstrip(",;").strip()
    if len(t) >= 2 and t[0] == t[-1] and t[0] in "\"'":
        t = t[1:-1]
    return t


def _scan_fields(lines) -> dict:
    """Plain text scan for description / version / named / notes / further.
    Returns {field: [(line number, value), ...]}; values may span a triple-quoted block."""
    found = {name: [] for name in INSPECT_FIELDS}
    i = 0
    while i < len(lines):
        m = _FIELD_RE.match(lines[i])
        if not m:
            i += 1
            continue
        name, value, last = m.group(1).lower(), m.group(2).strip(), i
        for q in ('"""', "'''"):
            if value.startswith(q):
                body = value[3:]
                if q in body:
                    value = body.split(q)[0].strip()
                else:
                    parts, j = [body], i + 1
                    while j < len(lines):
                        if q in lines[j]:
                            parts.append(lines[j].split(q)[0])
                            last = j
                            break
                        parts.append(lines[j])
                        j += 1
                    else:
                        last = len(lines) - 1
                    value = "\n".join(x.rstrip() for x in parts).strip()
                break
        else:
            value = _clean_value(value)
        found[name].append((i + 1, value))
        i = last + 1
    return found


def display_source_name(value) -> str:
    """Hide source prefixes in displayed names, without changing stored paths."""
    text = str(value or "")
    return re.sub(r"^(?:cpc_|cc_)", "", text, flags=re.I)


def py_card_fields(path) -> dict:
    """First module-level assignment of project, name and description in a .py file."""
    try:
        lines = Path(path).read_bytes()[:2_000_000].decode("utf-8", errors="replace").splitlines()
    except Exception:
        return {}
    pattern = re.compile(r"^(project|name|description)\s*[:=]\s*(.*)$", re.I)
    result = {}
    for field, hits in _scan_fields(lines).items():
        if field != "description":
            continue
        for lineno, value in hits:
            if pattern.match(lines[lineno - 1]) and field not in result:
                result[field] = textwrap.dedent(value).strip()
                break
    # The existing scanner handles quoted and multiline values consistently.
    extra = re.compile(r"^\s*(project|name)\s*[:=]\s*(.*)$", re.I)
    for index, line in enumerate(lines):
        match = extra.match(line)
        if not match or line[:1] in (" ", "\t", "#"):
            continue
        field = match.group(1).lower()
        if field in result:
            continue
        value = match.group(2).strip()
        for quote in (chr(34) * 3, chr(39) * 3):
            if value.startswith(quote):
                content = value[3:]
                if quote in content:
                    value = content.split(quote, 1)[0].strip()
                else:
                    parts = [content]
                    for following in lines[index + 1:]:
                        if quote in following:
                            parts.append(following.split(quote, 1)[0])
                            break
                        parts.append(following)
                    value = "\n".join(parts).strip()
                break
        else:
            value = _clean_value(value)
        result[field] = value
        if len(result) == 3:
            break
    return result


def py_description(path) -> str:
    """Text of the first module-level `description = "..."` (or triple-quoted) in a .py file, else ''.
    Indented and commented lines are skipped, so argparse(description=...) and the like are ignored."""
    try:
        lines = Path(path).read_bytes()[:2_000_000].decode("utf-8", errors="replace").splitlines()
    except Exception:
        return ""
    for lineno, value in _scan_fields(lines)["description"]:
        if lines[lineno - 1][:1] in (" ", "\t", "#"):
            continue
        text = textwrap.dedent(value or "").strip()
        if text:
            return text
    return ""


def inspect_py(path) -> str:
    """Plain text scan of a .py file (no ast): version/named/notes/further fields,
    then every import / from line in the order found."""
    try:
        lines = Path(path).read_bytes()[:2_000_000].decode("utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return "File not found."
    except Exception as exc:
        return f"Could not read the file.\n\n{exc}"

    found = _scan_fields(lines)

    imports, in_doc, i = [], None, 0
    while i < len(lines):
        line = lines[i]
        started_in_doc = in_doc is not None
        pos = 0
        while True:  # follow triple-quoted strings so docstring text is not read as imports
            if in_doc is None:
                m = _TRIPLE_RE.search(line, pos)
                if not m:
                    break
                in_doc, pos = m.group(), m.end()
            else:
                k = line.find(in_doc, pos)
                if k < 0:
                    break
                in_doc, pos = None, k + 3
        if not started_in_doc and _IMPORT_RE.match(line):
            text, start = line.strip(), i + 1
            if "(" in text and ")" not in text:
                while i + 1 < len(lines) and ")" not in text:
                    i += 1
                    text += " " + lines[i].strip()
            imports.append((start, " ".join(text.split())))
        i += 1

    out = [f"{Path(path).name}  -  {len(lines)} lines", "", "FIELDS"]
    for name in INSPECT_FIELDS:
        hits = found[name]
        for ln, val in hits[:INSPECT_MAX_PER_FIELD]:
            first, *rest = (val or "(empty)").split("\n")
            out.append(f"  {name:<11} line {ln:<5} {first}")
            out += [" " * 25 + r for r in rest]
        if len(hits) > INSPECT_MAX_PER_FIELD:
            out.append(f"  {name:<11} (+{len(hits) - INSPECT_MAX_PER_FIELD} more)")
    if not any(found.values()):
        out.append("  (none of description / version / named / notes / further found)")
    out += ["", f"IMPORTS - in order found ({len(imports)})"]
    out += [f"  {ln:>5}  {txt}" for ln, txt in imports] or ["  (none found)"]
    return "\n".join(out)


def read_source(path) -> str:
    try:
        data = Path(path).read_bytes()
    except FileNotFoundError:
        return "File not found."
    except Exception as exc:
        return f"Could not read the file.\n\n{exc}"
    text = data[:2_000_000].decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
    return text + ("\n\n... (truncated)" if len(data) > 2_000_000 else "")


# ---------------------------------------------------------------- panel
class GatewayController:
    def __init__(
        self,
        parent,
        app_title="Gateway",
        status_callback=None,
        store_path=None,
        double_click=True,
        status_bar=True,
        manage_title=False,
        title_base="",
        dev_config=None,
        dev_save=None,
        **_ignored,
    ):
        self.parent = parent
        self.window = parent.winfo_toplevel()
        self.app_title = app_title
        self.status_callback = status_callback
        self.double_click = bool(double_click)
        self.status_bar = bool(status_bar)
        self.status_var = tk.StringVar(master=parent, value="")
        self.mode_var = tk.StringVar(master=parent, value="")
        self.status_log: list[str] = []
        self._fg_time = 0.0          # when the last action message was shown
        self._log_win = None
        self._tip = None             # hover tooltip window
        self._tip_after = None
        self._tip_expire = None      # timer that closes a click-shown description
        self._first_pending = False  # first draw waits for the file/icon check, so cards appear once
        self._edit_app = None        # card whose JSON is loaded in the Edit JSON tab
        self._fixed_store = bool(store_path)         # a store given by the host is never switched
        if store_path:
            self.store_path, self.dev_active = Path(store_path), False
        else:
            self.store_path, self.dev_active = find_store()
        self.base_dir = self.store_path.parent       # relative paths in the card store start here
        self.files_var = tk.StringVar(master=parent, value="Recent files")
        self.file_var = tk.StringVar(master=parent, value="")
        self.file_mode_var = tk.StringVar(master=parent, value="dev" if DEV_SEARCH else "app")
        self._recent_files: list = []
        self.manage_title = bool(manage_title)       # standalone: the window title shows development mode
        self.title_base = str(title_base or app_title or "Gateway")
        self._dev_config, self._dev_save = dev_config, dev_save   # host's config dict + save function, if it has them
        self._config_win = None
        self._retired: list = []                     # records replaced by a reload, kept until the file check ends

        self.apps: list[dict] = []
        self.settings = {"sort": "Manual"}
        self._load()

        self.search_var = tk.StringVar()
        self.sort_var = tk.StringVar(value=self.settings.get("sort", "Manual"))
        self.recent_var = tk.StringVar(value="Recent")
        self.unlocked = False                      # Add / Link / drop / delete only work when True
        self.lock_var = tk.StringVar(value="Unlock")
        self._recent_items: list[dict] = []
        self.icon_refs: list = []
        self._icon_cache: dict = {}
        self._cols = 0
        self._resize_after = None
        self._search_after = None
        self._tab_key = ALL_KEY
        self._tab_keys: list[str] = []
        self._pages: list = []
        self._canvases: list = []
        self._card_widgets: dict = {}
        self._rendering = False
        self.selected = None

        self._fs: dict = {}          # file checks by record, filled in by a background thread
        self._desc_tried: set = set()  # .py paths already read for a description this session
        self._scan_busy = False
        self._last_scan = 0.0
        self._pending: dict = {}     # tab index -> cards still to be built (built when the tab is shown)
        self._gen = 0
        self._rendered = False

        self.dnd_ok = self._enable_dnd()
        self._build()
        # Render nothing until the parent is actually mapped (its tab is shown).
        self.parent.bind("<Map>", self._on_first_map, add="+")
        self._update_mode()
        self._update_title()
        if _PIN_PROBLEM:
            self.parent.after(300, self._pin_alert)
        self._status(f"Gateway | ready | {len(self.apps)} cards from {self.store_path.name}"
                     + (" (development file)" if self.dev_active else ""))
        if self.parent.winfo_ismapped():  # already on screen when created: no Map event will come
            self._rendered = True
            self.parent.after_idle(self._first_render)

    @property
    def app_count(self) -> int:
        return len(self.apps)

    # ---------------------------------------------------------- status
    def _status(self, text, background=False):
        """Announce a message in the status strip, the log and the host's status_callback.

        background=True is for housekeeping (statistics after a refresh, file checks): it is
        always logged, but only shown while no action message is fresh (4 seconds), so it
        never wipes out the result of something the user just did."""
        text = str(text)
        now = time.time()
        shown = text[len("Gateway | "):] if text.startswith("Gateway | ") else text
        line = f"{datetime.now().strftime('%H:%M:%S')}  {shown}"
        self.status_log.append(line)
        del self.status_log[:-200]
        if background and now - self._fg_time < 4:
            return
        if not background:
            self._fg_time = now
        try:
            self.status_var.set(line)
        except tk.TclError:
            pass
        if callable(self.status_callback):
            try:
                self.status_callback(text)
            except Exception:
                pass

    def _update_mode(self):
        missing = sum(1 for a in self.apps
                      if (self._fs.get(id(a)) or {}).get("missing"))
        parts = ([f"Development: {self.store_path.name}"] if self.dev_active else [])
        parts += ["Unlocked" if self.unlocked else "Locked", f"Sort: {self.sort_var.get()}",
                 "Drag-drop on" if self.dnd_ok else "Drag-drop off"]
        if missing:
            parts.append(f"{missing} missing")
        self.mode_var.set(" | ".join(parts))
        self._update_file_bar()

    # ---------------------------------------------------------- gateway file (location, recent files, mode)
    def _cfg(self):
        """(config dict, save function) that hold the chosen file, the recent list and the mode."""
        if self._dev_config is not None and callable(self._dev_save):
            return self._dev_config, self._dev_save
        if getattr(self, "_module_cfg", None) is None:
            self._module_cfg = _module_dev_config()      # one shared pair, so the file bar and Config agree
        return self._module_cfg

    def _file_kind(self) -> str:
        if self._fixed_store:
            return "set by the host program"
        if STORE_FILE and path_key(STORE_FILE) == path_key(str(self.store_path)):
            return "chosen file"
        if STORE_FILE:
            return "chosen file not found - automatic lookup in use"
        if DEV_SEARCH:
            name = _dev_file_name(DEV_NAME)
            return (f"Developer mode: {name}" if self.dev_active
                    else f"Developer mode: {name} not found, using {STORE_NAME}")
        return "App mode"

    @staticmethod
    def _tail(text, limit=95) -> str:
        text = str(text)
        return text if len(text) <= limit else "\u2026" + text[-(limit - 1):]

    def _update_file_bar(self):
        if not hasattr(self, "file_bar"):
            return
        self.file_var.set(f"{self._tail(native_text(str(self.store_path)))}   [{self._file_kind()}]")
        self.file_mode_var.set("dev" if DEV_SEARCH else "app")

    def _remember_dev(self):
        """Developer mode: the development file in use goes into the recent-files list."""
        if DEV_SEARCH and self.dev_active and not STORE_FILE:
            config, save = self._cfg()
            if remember_file(config, self.store_path):
                save()

    def _pin_alert(self):
        global _PIN_PROBLEM
        text, _PIN_PROBLEM = _PIN_PROBLEM, ""
        if text:
            self._status("Gateway | the chosen gateway file was not found - using the automatic lookup")
            messagebox.showwarning(self.app_title, text, parent=self.window)

    def _refresh_files(self):
        config, _save = self._cfg()
        self._recent_files = recent_files(config)
        self.files_combo["values"] = [
            f"{Path(f).name}  -  {Path(f).parent}" + ("  [development]" if _is_dev_file(f) else "")
            + ("" if Path(f).is_file() else "  (missing)")
            for f in self._recent_files]

        self._bind_files_hover()

    def _bind_files_hover(self):
        """Mouse over an entry of the recent-files drop-down shows its full path (the drop-down is only
        as wide as the box).  The drop-down's own list widget is bound once, the first time it exists."""
        if getattr(self, "_files_hover_done", False):
            return
        try:
            tkc = self.files_combo.tk
            lb = f"{tkc.call('ttk::combobox::PopdownWindow', str(self.files_combo))}.f.l"
            tkc.call("bind", lb, "<Motion>", self.files_combo.register(self._files_hover) + " %W %y %X %Y")
            tkc.call("bind", lb, "<Leave>", self.files_combo.register(self._files_tip_hide))
            tkc.call("bind", lb, "<Unmap>", self.files_combo.register(self._files_tip_hide))
            self._files_hover_done = True
        except Exception:
            pass

    def _files_hover(self, widget, y, root_x, root_y):
        try:
            index = int(self.files_combo.tk.call(widget, "nearest", int(y)))
            path = self._recent_files[index]
        except Exception:
            self._files_tip_hide()
            return
        text = native_text(path) + ("" if Path(path).is_file() else "\n(missing)")
        tip = getattr(self, "_files_tip", None)
        try:
            if tip is None or not tip.winfo_exists():
                tip = self._files_tip = tk.Toplevel(self.window)
                tip.wm_overrideredirect(True)
                try:
                    tip.attributes("-topmost", True)
                except tk.TclError:
                    pass
                self._files_tip_label = tk.Label(tip, justify="left", background="#ffffe1", foreground="#000000",
                                                 relief="solid", borderwidth=1, padx=4, pady=2,
                                                 font=("Segoe UI", 8))
                self._files_tip_label.pack()
            self._files_tip_label.configure(text=text)
            tip.wm_geometry(f"+{int(root_x) + 14}+{int(root_y) + 18}")
            tip.deiconify()
        except tk.TclError:
            pass

    def _files_tip_hide(self, *_args):
        tip = getattr(self, "_files_tip", None)
        try:
            if tip is not None and tip.winfo_exists():
                tip.withdraw()
        except tk.TclError:
            pass

    def _files_selected(self, _event=None):
        self._files_tip_hide()
        index = self.files_combo.current()
        self.files_var.set("Recent files")
        if 0 <= index < len(self._recent_files):
            self._set_file(self._recent_files[index], create=False)

    def choose_store(self):
        start = self.store_path
        picked = filedialog.asksaveasfilename(
            parent=self.window, title="Gateway file",
            initialdir=str(start.parent) if start.parent.is_dir() else str(Path.home()),
            initialfile=start.name, defaultextension=".json",
            filetypes=(("JSON", "*.json"), ("All files", "*.*")), confirmoverwrite=False)
        if picked:
            self._set_file(picked, create=True)

    def use_auto(self):
        """Forget the chosen file: back to the App / Developer mode lookup."""
        self._set_file("", create=False)

    def _set_file(self, picked, create=False):
        """Use `picked` as the gateway file ("" = automatic lookup), reload, and remember it.
        A missing file or folder is reported in an alert; nothing is blocked or changed by it."""
        if self._fixed_store:
            self._status("Gateway | the gateway file is set by the host program and is not switched here")
            return
        config, save = self._cfg()
        old = STORE_FILE
        path = Path(str(picked)).expanduser() if picked else None
        if path is not None:
            if not path.parent.is_dir():
                messagebox.showwarning(self.app_title, f"Folder not found:\n\n  {path.parent}\n\n"
                                       "The gateway file was not changed.", parent=self.window)
                return
            if not path.is_file():
                if not create:
                    messagebox.showwarning(self.app_title, f"File not found:\n\n  {path}\n\n"
                                           "The gateway file was not changed.", parent=self.window)
                    return
                try:
                    write_store(path, {"apps": [], "settings": {"sort": "Manual"}})
                except Exception as exc:
                    messagebox.showwarning(self.app_title, f"Could not create:\n\n  {path}\n\n{exc}\n\n"
                                           "The gateway file was not changed.", parent=self.window)
                    return
        leaving = self.store_path if self.store_path.is_file() else None
        set_store_file(str(path) if path else "")
        self._reload_store()
        if path is not None and path_key(str(self.store_path)) != path_key(str(path)):
            set_store_file(old)       # the switch did not happen (unreadable file, or edits kept)
            self._update_file_bar()
            self._status(f"Gateway | still using {self.store_path}")
            return
        self._pin_alert()
        if leaving is not None:
            remember_file(config, leaving)
        config["gateway_file"] = STORE_FILE
        remember_file(config, self.store_path)
        save()
        self.render()
        self._scan_async(force=True)
        self._update_file_bar()
        self._status(f"Gateway | now using {self.store_path} | {len(self.apps)} cards | "
                     + ("chosen file" if STORE_FILE else "automatic lookup"))

    def set_mode(self, developer):
        """App mode / Developer mode (the development file search on or off)."""
        config, save = self._cfg()
        apply_mode(config, save, developer)
        self.refresh()
        self._remember_dev()
        self._pin_alert()
        note = (" (a chosen file is in use - click Auto to use the mode lookup)"
                if STORE_FILE and not self._fixed_store else "")
        self._status(f"Gateway | {'Developer' if developer else 'App'} mode | {self.store_path}{note}")

    def open_config(self):
        """Config window (development file, search on/off, NAME, copy between files).  Shown by the
        Config... button while unlocked, so it is available when Gateway is embedded in another program."""
        try:
            if self._config_win is not None and self._config_win.winfo_exists():
                self._config_win.deiconify()
                self._config_win.lift()
                return
        except tk.TclError:
            pass
        if self._dev_config is not None and callable(self._dev_save):
            config, save = self._dev_config, self._dev_save
        else:
            config, save = self._cfg()
        win = self._config_win = tk.Toplevel(self.window)
        win.title(f"{self.title_base} - Config")
        win.transient(self.window)
        frame = ttk.Frame(win, padding=(0, 0, 0, 6))
        frame.pack(fill="both", expand=True)
        _dev_file_controls(frame, config, save, lambda: self)
        win.minsize(640, 0)
        win.bind("<Escape>", lambda _e: win.destroy())
        self._status("Gateway | config opened")

    def _update_title(self):
        """Standalone window title: "Development: NAME" while the development file is in use."""
        if not self.manage_title:
            return
        try:
            self.window.title(f"{self.title_base} - Development: {self.store_path.name}"
                              if self.dev_active else self.title_base)
        except tk.TclError:
            pass

    def _show_log(self):
        try:
            if self._log_win is not None and self._log_win.winfo_exists():
                self._log_win.destroy()
        except tk.TclError:
            pass
        win = self._log_win = tk.Toplevel(self.window)
        win.title(f"{self.app_title} - status log")
        win.geometry("680x320")
        win.transient(self.window)
        bg = getattr(self, "_card_bg", "#f0f0f0")
        text = tk.Text(win, wrap="none", font=("Consolas", 9), bd=0, highlightthickness=0, padx=8, pady=6,
                       background=bg, foreground=contrast_fg(bg))
        bar = ttk.Scrollbar(win, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=bar.set)
        bar.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.insert("1.0", "\n".join(self.status_log) or "(nothing yet)")
        text.see("end")
        text.configure(state="disabled")
        win.bind("<Escape>", lambda _e: win.destroy())

    # ---------------------------------------------------------- storage
    def _target(self, app) -> str:
        """The record's target as a working path (a relative path is taken from gateway.json's folder)."""
        return resolve_target(app.get("app_full_path"), self.base_dir)

    def _stat(self):
        try:
            info = self.store_path.stat()
            return (info.st_mtime_ns, info.st_size)
        except OSError:
            return None

    def _mark_saved(self):
        self._stamp = self._stat()
        self._origin = {id(a): copy.deepcopy(a) for a in self.apps}

    def _load(self):
        self._top = {}
        try:
            if self.store_path.is_file():
                apps, settings, self._top = read_store(self.store_path)
                self.settings.update(settings)
                self.apps = [dict(a) for a in apps]
        except Exception as exc:
            self.apps = []
            self._status(f"Gateway | could not read {self.store_path.name}: {exc}")
        self._mark_saved()

    def _save(self):
        self.settings["sort"] = self.sort_var.get()
        try:
            if self._stamp != self._stat() and self.store_path.is_file():   # another tool wrote it meanwhile
                if merge_records(self.apps, self._origin, read_store(self.store_path)[0], self.base_dir):
                    self.parent.after_idle(self.render)
            write_store(self.store_path, {"apps": self.apps, "settings": self.settings, **self._top})
            self._mark_saved()
            return True
        except Exception as exc:
            self._status(f"Gateway | could not save {self.store_path.name}: {exc}")
            messagebox.showerror(self.app_title, f"Could not save {self.store_path}\n\n{exc}",
                                 parent=self.window)
            return False

    # ---------------------------------------------------------- drag and drop
    def _enable_dnd(self) -> bool:
        if DND_FILES is None:
            return False
        try:
            self.window.tk.call("package", "present", "tkdnd")
            return True
        except tk.TclError:
            pass
        try:  # host root was a plain tk.Tk(): try to load tkdnd into it
            from tkinterdnd2 import TkinterDnD
            TkinterDnD._require(self.window)
            return True
        except Exception:
            return False

    def _register_drop(self, widget):
        if not self.dnd_ok:
            return
        try:
            widget.drop_target_register(DND_FILES, DND_TEXT)
            widget.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            pass

    def toggle_lock(self):
        self.unlocked = not self.unlocked
        self.lock_var.set("Lock" if self.unlocked else "Unlock")
        if self.unlocked:
            self.add_btn.pack(side="left", before=self.lock_label)
            self.link_btn.pack(side="left", padx=(4, 4), before=self.lock_label)
            self.config_btn.pack(side="left", padx=(0, 8), before=self.lock_label)
            self.file_bar.pack(fill="x")
        else:
            self.add_btn.pack_forget()
            self.link_btn.pack_forget()
            self.config_btn.pack_forget()
            self.file_bar.pack_forget()
        self.render()  # rebuilds the cards so the ✕ appears / disappears
        self._status("Gateway | unlocked: Add, Link, drag-drop, select and remove are enabled"
                     if self.unlocked else "Gateway | locked: double-click a card to launch it")

    def _on_drop(self, event):
        if not self.unlocked:
            self._status("Gateway | drop refused: Gateway is locked (click Unlock first)")
            return "refuse_drop"
        raw = str(getattr(event, "data", "") or "")
        if raw:
            try:
                values = list(self.window.tk.splitlist(raw))
            except Exception:
                values = [raw]
            if values and not any(Path(v.strip('"')).exists() for v in values) and is_link(raw):
                values = [raw.strip()]
            self.add_items(values)
        return getattr(event, "action", "copy") or "copy"

    # ---------------------------------------------------------- adding
    def _drop_project(self) -> str:
        return "" if self._tab_key == ALL_KEY else self._tab_key

    def _sync_py_fields(self, app):
        """Copy the first Python field values into the corresponding card fields."""
        target = self._target(app)
        if is_link(target) or Path(target).suffix.lower() not in PY_SUFFIXES:
            return False
        changed = False
        for field, value in py_card_fields(target).items():
            field = {"name": "app_name", "description": "desc"}.get(field, field)
            if app.get(field) != value:
                app[field] = value
                changed = True
        return changed

    def _new_record(self, name, target, project):
        return {
            "app_name": name,
            "desc": "",
            "app_full_path": store_target(target, self.base_dir),
            "project": project,
            "icon": "",
            "date_added": datetime.now().astimezone().isoformat(timespec="seconds"),
            "last_run": "",
            "run_count": 0,
        }

    def _find(self, target):
        key = path_key(target)
        return next((a for a in self.apps if path_key(self._target(a)) == key), None)

    def _add_one(self, raw, project) -> str:
        text = str(raw or "").strip().strip('"').strip("{}")
        if not text:
            return "ignored"
        if is_link(text):
            if self._find(text):
                return "duplicate"
            parts = urlsplit(text)
            name = unquote(Path(parts.path).name).strip() or parts.netloc
            self.apps.append(self._new_record(name, text, project))
            return "added"
        path = Path(text).expanduser()
        if not path.exists():
            return "ignored"
        path = path.resolve()
        if self._find(path):
            return "duplicate"
        name = display_source_name(path.stem if path.is_file() else path.name)
        name = name.replace("_", " ").replace("-", " ").strip().title()
        app = self._new_record(name or path.name, str(path), project)
        # An .ico with the same name in the same folder is stored as the card's icon (file name only).
        if path.is_file() and path.suffix.lower() != ".ico":
            ico = path.with_suffix(".ico")
            if ico.is_file():
                app["icon"] = ico.name
        self._sync_py_fields(app)
        self.apps.append(app)
        return "added"

    def add_items(self, values):
        project = self._drop_project()
        counts = {"added": 0, "duplicate": 0, "ignored": 0}
        names = []
        for value in values:
            result = self._add_one(value, project)
            counts[result] += 1
            if result == "added":
                names.append(str(self.apps[-1].get("app_name", "")))
        if counts["added"]:
            self._save()
            self.render()
            self._scan_async()
        parts = []
        if counts["added"]:
            shown = ", ".join(names[:3]) + (" ..." if len(names) > 3 else "")
            parts.append(f"added {counts['added']} ({shown})")
        if counts["duplicate"]:
            parts.append(f"{counts['duplicate']} already present")
        if counts["ignored"]:
            parts.append(f"{counts['ignored']} not usable")
        if not parts:
            parts.append("nothing to add")
        self._status("Gateway | " + ", ".join(parts))

    def choose_files(self):
        self._status("Gateway | choose files to add...")
        paths = filedialog.askopenfilenames(parent=self.window, title="Add files to Gateway")
        if paths:
            self.add_items(list(paths))
        else:
            self._status("Gateway | add cancelled")

    def choose_link(self):
        self._status("Gateway | enter a web address to add...")
        link = simpledialog.askstring(self.app_title, "Web address (http or https):", parent=self.window)
        if not link:
            self._status("Gateway | add link cancelled")
        else:
            if is_link(link):
                self.add_items([link.strip()])
            else:
                self._status("Gateway | not added: that is not an http(s) link")
                messagebox.showwarning(self.app_title, "That is not an http(s) link.", parent=self.window)

    # ---------------------------------------------------------- UI
    def _build(self):
        p = self.parent
        p.columnconfigure(0, weight=1)
        p.rowconfigure(1, weight=1)

        head_wrap = ttk.Frame(p)
        head_wrap.grid(row=0, column=0, columnspan=2, sticky="ew")
        top = ttk.Frame(head_wrap, padding=(8, 6, 8, 2))
        top.pack(fill="x")
        # unlocked only: current gateway file (small text), App / Developer mode, recent files, choose / auto
        self.file_bar = ttk.Frame(head_wrap, padding=(8, 0, 8, 2))
        ttk.Label(self.file_bar, text="Mode", font=("Segoe UI", 8)).pack(side="left")
        ttk.Radiobutton(self.file_bar, text="App", value="app", variable=self.file_mode_var,
                        command=lambda: self.set_mode(False)).pack(side="left", padx=(4, 0))
        ttk.Radiobutton(self.file_bar, text="Developer", value="dev", variable=self.file_mode_var,
                        command=lambda: self.set_mode(True)).pack(side="left", padx=(4, 8))
        self.files_combo = ttk.Combobox(self.file_bar, state="readonly", width=22, textvariable=self.files_var,
                                        postcommand=self._refresh_files)
        self.files_combo.pack(side="left", padx=(0, 4))
        self.files_combo.bind("<<ComboboxSelected>>", self._files_selected)
        ttk.Button(self.file_bar, text="Choose\u2026", command=self.choose_store).pack(side="left", padx=(0, 4))
        ttk.Button(self.file_bar, text="Auto", width=6, command=self.use_auto).pack(side="left", padx=(0, 10))
        ttk.Label(self.file_bar, textvariable=self.file_var, font=("Segoe UI", 8), anchor="w").pack(
            side="left", fill="x", expand=True)
        self.add_btn = ttk.Button(top, text="Add…", command=self.choose_files)    # packed only while unlocked
        self.link_btn = ttk.Button(top, text="Link…", command=self.choose_link)  # packed only while unlocked
        self.config_btn = ttk.Button(top, text="Config…", command=self.open_config)  # packed only while unlocked
        self.lock_label = ttk.Label(top, textvariable=self.lock_var, cursor="hand2",
                                    font=("Segoe UI", 9, "underline"))
        self.lock_label.pack(side="left", padx=(0, 10))
        self.lock_label.bind("<Button-1>", lambda e: self.toggle_lock())
        self.refresh_label = ttk.Label(top, text="Refresh", cursor="hand2",
                                       font=("Segoe UI", 9, "underline"))
        self.refresh_label.pack(side="left", padx=(0, 10))
        self.refresh_label.bind("<Button-1>", lambda e: self.refresh())
        self.recent_combo = ttk.Combobox(top, state="readonly", width=30, textvariable=self.recent_var,
                                         postcommand=self._refresh_recent)
        self.recent_combo.pack(side="left", padx=(0, 12))
        self.recent_combo.bind("<<ComboboxSelected>>", self._recent_selected)
        ttk.Label(top, text="Sort").pack(side="left")
        combo = ttk.Combobox(top, state="readonly", width=10, textvariable=self.sort_var, values=SORTS)
        combo.pack(side="left", padx=(3, 10))
        combo.bind("<<ComboboxSelected>>", lambda e: self._sort_changed())
        ttk.Label(top, text="Search").pack(side="left")
        entry = ttk.Entry(top, textvariable=self.search_var, width=18)
        entry.pack(side="left", padx=(3, 2))
        ttk.Button(top, text="X", width=3, command=self._clear_search).pack(side="left")
        self.search_var.trace_add("write", lambda *_: self._search_changed())
        self.stats_var = tk.StringVar(value="")
        ttk.Label(top, textvariable=self.stats_var).pack(side="right")

        self.pane = ttk.PanedWindow(p, orient="vertical")
        self.pane.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=6, pady=(0, 6))
        self.tabs = ttk.Notebook(self.pane)
        self.pane.add(self.tabs, weight=3)
        self.tabs.bind("<<NotebookTabChanged>>", self._tab_changed)
        self.tabs.bind("<Configure>", self._on_tabs_configure)
        self.tabs.bind("<Map>", self._on_map)

        # details area: added to the pane on the first click on a card
        self.details = ttk.Frame(self.pane)
        head = ttk.Frame(self.details, padding=(4, 4, 4, 2))
        head.pack(fill="x")
        self.details_title = ttk.Label(head, text="", font=("Segoe UI", 9, "bold"))
        self.details_title.pack(side="left")
        ttk.Button(head, text="Close", command=self._close_clicked).pack(side="right")
        self.lock_label2 = ttk.Label(head, textvariable=self.lock_var, cursor="hand2",
                                     font=("Segoe UI", 9, "underline"))
        self.lock_label2.pack(side="right", padx=(0, 12))
        self.lock_label2.bind("<Button-1>", lambda e: self.toggle_lock())
        self.details_nb = ttk.Notebook(self.details)
        self.details_nb.pack(fill="both", expand=True)
        self.detail_frame, self.detail_text = self._text_page(self.details_nb)
        self.inspect_frame, self.inspect_text = self._text_page(self.details_nb)
        self.source_frame, self.source_text = self._text_page(self.details_nb, wrap="none")
        self.details_nb.add(self.detail_frame, text="Details")
        self.edit_frame, self.edit_text = self._edit_page(self.details_nb)
        self.details_nb.add(self.edit_frame, text="Edit JSON")
        for tag, func in (("lnk_json", self._open_store), ("lnk_file", self._open_selected),
                          ("lnk_dir", self._open_selected_dir)):
            self.detail_text.tag_configure(tag, underline=True)
            self.detail_text.tag_bind(tag, "<Button-1>", lambda e, f=func: f())
            self.detail_text.tag_bind(tag, "<Enter>", lambda e: self.detail_text.configure(cursor="hand2"))
            self.detail_text.tag_bind(tag, "<Leave>", lambda e: self.detail_text.configure(cursor=""))

        if self.status_bar:   # status strip: last message (click for the log) and the current mode
            bar = ttk.Frame(p)
            bar.grid(row=2, column=0, columnspan=2, sticky="ew")
            ttk.Separator(bar, orient="horizontal").pack(side="top", fill="x")
            ttk.Label(bar, textvariable=self.mode_var, anchor="e", padding=(8, 2),
                      font=("Segoe UI", 8)).pack(side="right")
            self.status_label = ttk.Label(bar, textvariable=self.status_var, anchor="w", width=1,
                                          padding=(8, 2), cursor="hand2", font=("Segoe UI", 8))
            self.status_label.pack(side="left", fill="x", expand=True)
            self.status_label.bind("<Button-1>", lambda _e: self._show_log())

        for w in (p, top, self.pane, self.tabs, self.details, self.detail_text, self.inspect_text, self.source_text):
            self._register_drop(w)

    def _sort_changed(self):
        self._save()
        self.render()
        self._status(f"Gateway | sorted by {self.sort_var.get()}")

    def _clear_search(self):
        self.search_var.set("")

    def _close_clicked(self):
        if self._edit_dirty():
            if not messagebox.askyesno(self.app_title, "Discard the unsaved JSON edits?", parent=self.window):
                return
        self._close_details()
        self._status("Gateway | details closed")

    @staticmethod
    def _text_page(parent, wrap="word"):
        frame = ttk.Frame(parent)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        text = tk.Text(frame, wrap=wrap, height=8, bd=0, highlightthickness=0, padx=8, pady=6,
                       font=("Consolas", 9))
        bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=bar.set, state="disabled")
        text.grid(row=0, column=0, sticky="nsew")
        bar.grid(row=0, column=1, sticky="ns")
        if wrap == "none":
            hbar = ttk.Scrollbar(frame, orient="horizontal", command=text.xview)
            text.configure(xscrollcommand=hbar.set)
            hbar.grid(row=1, column=0, sticky="ew")
        return frame, text

    def _edit_page(self, parent):
        """Editable JSON of the selected card, with Save / Revert."""
        frame = ttk.Frame(parent)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        text = tk.Text(frame, wrap="none", undo=True, height=8, bd=0, highlightthickness=0, padx=8, pady=6,
                       font=("Consolas", 9))
        bar = ttk.Scrollbar(frame, orient="vertical", command=text.yview)
        hbar = ttk.Scrollbar(frame, orient="horizontal", command=text.xview)
        text.configure(yscrollcommand=bar.set, xscrollcommand=hbar.set)
        text.grid(row=0, column=0, sticky="nsew")
        bar.grid(row=0, column=1, sticky="ns")
        hbar.grid(row=1, column=0, sticky="ew")
        buttons = ttk.Frame(frame, padding=(6, 4))
        buttons.grid(row=2, column=0, columnspan=2, sticky="ew")
        ttk.Button(buttons, text="Save", command=self._json_save).pack(side="left")
        ttk.Button(buttons, text="Revert", command=self._json_revert).pack(side="left", padx=(6, 12))
        ttk.Label(buttons, text="Edit this card's record, then Save (Ctrl+S). Must be a valid JSON object."
                  ).pack(side="left")
        text.bind("<Control-s>", lambda _e: (self._json_save(), "break")[1])
        return frame, text

    def _load_edit(self, app):
        self._edit_app = app
        self.edit_text.delete("1.0", "end")
        self.edit_text.insert("1.0", json.dumps(app, indent=2, ensure_ascii=False))
        self.edit_text.edit_reset()
        self.edit_text.edit_modified(False)

    def _edit_dirty(self) -> bool:
        return bool(self.selected is not None and self._edit_app is self.selected
                    and self.edit_text.edit_modified())

    def _json_revert(self):
        if self.selected is None:
            return
        self._load_edit(self.selected)
        self._status(f"Gateway | JSON reverted for {self.selected.get('app_name', '')}")

    def _json_save(self):
        app = self.selected
        if app is None:
            return
        raw = self.edit_text.get("1.0", "end").strip()
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            self.edit_text.mark_set("insert", f"{exc.lineno}.{max(0, exc.colno - 1)}")
            self.edit_text.see("insert")
            self.edit_text.focus_set()
            self._status(f"Gateway | JSON not saved: line {exc.lineno}, column {exc.colno}: {exc.msg}")
            return
        if not isinstance(data, dict):
            self._status("Gateway | JSON not saved: the record must be an object { ... }")
            return
        for field in ("app_full_path", "icon"):
            if isinstance(data.get(field), str):
                data[field] = store_text(data[field])
        app.clear()
        app.update(data)                       # same dict object: selection and order are kept
        self._sync_py_fields(app)
        if self._tab_key != ALL_KEY:           # the view follows the card if its project changed
            self._tab_key = str(app.get("project", "") or "").strip()
        self.edit_text.edit_modified(False)
        self._save()
        self.render()
        self._status(f"Gateway | JSON saved for {app.get('app_name', '')}")

    def _wheel(self, event):
        self._tip_hide()
        try:
            canvas = self._canvases[self.tabs.index(self.tabs.select())]
            num = getattr(event, "num", None)
            step = -1 if num == 4 else 1 if num == 5 else int(-event.delta / 120)
            if step:
                canvas.yview_scroll(step, "units")
        except Exception:
            pass

    def _on_tabs_configure(self, _event):
        if self._resize_after is not None:
            self.parent.after_cancel(self._resize_after)
        self._resize_after = self.parent.after(100, self._maybe_reflow)

    def _maybe_reflow(self):
        if not self._rendered or self._first_pending:
            return
        self._resize_after = None
        if self.tabs.winfo_width() < 100:
            return  # not laid out yet
        if self._columns() != self._cols:
            self.render()

    def _on_first_map(self, event):
        if self._rendered or event.widget is not self.parent:
            return
        self._rendered = True
        self.parent.after_idle(self._first_render)

    def _first_render(self):
        """First draw.  The file / icon check runs first and the cards are drawn once it has
        finished, so they appear a single time, already with their icons (drawing at once and
        again after the check made them show twice, the first time without images)."""
        self._first_pending = True
        self._scan_async()
        if not self._scan_busy:      # nothing to check (no cards): draw now
            self._first_pending = False
            self.render()

    def _on_map(self, _event=None):
        # Existing cards remain intact when the host tab is shown again.
        pass

    def _columns(self):
        return max(1, (self.tabs.winfo_width() - 24) // CARD_MIN_WIDTH)

    def _tab_changed(self, _event=None):
        if self._rendering:
            return
        try:
            index = self.tabs.index(self.tabs.select())
            self._tab_key = self._tab_keys[index]
        except Exception:
            return
        self._populate_page(index)
        try:
            self._status(f"Gateway | tab {self.tabs.tab(index, 'text')}")
        except tk.TclError:
            pass

    def _search_changed(self):
        if self._search_after is not None:
            self.parent.after_cancel(self._search_after)
        self._search_after = self.parent.after(150, self._run_search)

    def _run_search(self):
        self._search_after = None
        self.render()
        query = self.search_var.get().strip()
        if query:
            self._status(f"Gateway | search '{query}': {len(self._visible())} match(es)")
        else:
            self._status("Gateway | search cleared")

    # ---------------------------------------------------------- data views
    def _visible(self):
        query = self.search_var.get().strip().casefold()
        out = []
        for app in self.apps:
            if query:
                hay = " ".join(str(app.get(k, "") or "") for k in
                               ("app_name", "desc", "project", "app_full_path")).casefold()
                if query not in hay:
                    continue
            out.append(app)
        mode = self.sort_var.get()
        if mode == "Name":
            out.sort(key=lambda a: str(a.get("app_name", "")).casefold())
        elif mode == "Recent":
            out.sort(key=lambda a: str(a.get("last_run", "") or ""), reverse=True)
        elif mode == "Most used":
            out.sort(key=lambda a: int(a.get("run_count", 0) or 0), reverse=True)
        return out

    # ---------------------------------------------------------- theme
    def _theme_base(self):
        try:
            name = ttk.Style(self.window).lookup("TFrame", "background") or self.window.cget("background")
            return tuple(v >> 8 for v in self.window.winfo_rgb(name))
        except Exception:
            return (240, 240, 240)

    def _apply_theme(self):
        """Canvas follows the host's frame colour; cards are a shade of it."""
        r, g, b = self._theme_base()
        self._canvas_bg = "#%02x%02x%02x" % (r, g, b)
        dark = (0.299 * r + 0.587 * g + 0.114 * b) < 128
        shade = (lambda v: int(v + (255 - v) * 0.14)) if dark else (lambda v: int(v * 0.9))
        self._card_bg = "#%02x%02x%02x" % (shade(r), shade(g), shade(b))
        fg = contrast_fg(self._card_bg)
        for t in (self.detail_text, self.inspect_text, self.source_text, self.edit_text):
            t.configure(background=self._card_bg, foreground=fg, insertbackground=fg)
        link = "#6cb6ff" if dark else "#0645ad"
        for tag in ("lnk_json", "lnk_file", "lnk_dir"):
            self.detail_text.tag_configure(tag, foreground=link)

    def _number(self, app):
        return next((i for i, a in enumerate(self.apps, 1) if a is app), 0)

    # ---------------------------------------------------------- recent list
    @staticmethod
    def _when(iso):
        try:
            dt = datetime.fromisoformat(str(iso))
            today = datetime.now(dt.tzinfo).date()
            return dt.strftime("%H:%M") if dt.date() == today else dt.strftime("%b %d %H:%M")
        except Exception:
            return ""

    def _refresh_recent(self):
        ran = [a for a in self.apps if a.get("last_run")]
        ran.sort(key=lambda a: str(a.get("last_run")), reverse=True)
        self._recent_items = ran[:RECENT_LIMIT]
        self.recent_combo["values"] = [
            f"{self._number(a)}  {a.get('app_name', '')}  -  {self._when(a.get('last_run'))}" for a in self._recent_items
        ]

    def _recent_selected(self, _event=None):
        index = self.recent_combo.current()
        self.recent_var.set("Recent")
        if 0 <= index < len(self._recent_items):
            self.launch(self._recent_items[index])

    # ---------------------------------------------------------- render
    def _reload_store(self) -> bool:
        """Find the card store again (the development file first, when that search is on) and read
        it from disk.  True when a different file is now in use.  If the file cannot be read, the
        cards already loaded stay and an alert says why."""
        before = (str(self.store_path), self.dev_active)
        if self._edit_dirty() and not messagebox.askyesno(
                self.app_title, "Discard the unsaved JSON edits and reload the file?", parent=self.window):
            self._status("Gateway | reload skipped: the unsaved JSON edits were kept")
            return False
        path, dev = (self.store_path, self.dev_active) if self._fixed_store else find_store()
        try:
            apps, settings, top = read_store(path) if path.is_file() else ([], {}, {})
        except Exception as exc:
            self._status(f"Gateway | could not reload {path.name}: {exc}")
            messagebox.showwarning(
                self.app_title,
                f"Could not read {path}\n\n{exc}\n\nThe cards already loaded are still shown.",
                parent=self.window)
            return False
        self._close_details()
        self._retired = self.apps
        self.store_path, self.dev_active = path, dev
        self.base_dir = path.parent
        self._top = top
        self.settings = {"sort": "Manual"}
        self.settings.update(settings)
        self.apps = [dict(a) for a in apps]
        self._fs.clear()
        self._desc_tried.clear()
        self.sort_var.set(self.settings.get("sort", "Manual"))
        self._mark_saved()
        self._update_title()
        return (str(path), dev) != before

    def refresh(self):
        """Reload the card store from disk (finding it again, development file first when that
        search is on), rebuild the cards and repeat the file checks."""
        switched = self._reload_store()
        self.render()
        self._scan_async(force=True)
        kind = " (development file)" if self.dev_active else ""
        self._status(("Gateway | switched to " if switched else "Gateway | cards refreshed from ")
                     + f"{self.store_path.name}{kind} | {len(self.apps)} cards")
        self._pin_alert()     # a chosen gateway file that has gone missing is reported, then the lookup is used
        self._remember_dev()

    def render(self):
        self._tip_hide()
        self._rendering = True
        try:
            self._apply_theme()
            self._refresh_recent()
            for tab in self.tabs.tabs():
                self.tabs.forget(tab)
            for page in self._pages:
                page.destroy()
            self._pages, self._canvases, self._tab_keys = [], [], []
            self.icon_refs.clear()
            self._card_widgets.clear()
            self._pending.clear()
            self._gen += 1

            items = self._visible()
            self._cols = cols = self._columns()
            groups: dict[str, list] = {}
            for app in items:
                groups.setdefault(str(app.get("project", "") or "").strip(), []).append(app)
            keys = sorted((k for k in groups if k), key=str.casefold)
            if "" in groups:
                keys.insert(0, "")
            keys.insert(0, ALL_KEY)
            groups[ALL_KEY] = items
            wrap = max(120, self.tabs.winfo_width() // cols - (ICON_SIZE + 48))
            for key in keys:
                self._make_page(key, groups.get(key, []), cols, wrap)
            want = self._tab_key if self._tab_key in self._tab_keys else (self._tab_keys[0] if self._tab_keys else "")
            if want in self._tab_keys:
                self.tabs.select(self._tab_keys.index(want))
            self._tab_key = want
        finally:
            self._rendering = False
        if self._tab_keys:
            self._populate_page(self._tab_keys.index(self._tab_key))

        if self.selected is not None:
            if any(a is self.selected for a in self.apps):
                self._show_details(self.selected)
            else:
                self.selected = None
                self._close_details()
        projects = {str(a.get("project", "") or "").strip() for a in self.apps} - {""}
        self.stats_var.set(f"{len(self.apps)} cards | {len(items)} shown | {len(projects)} projects")
        self._update_mode()
        self._status(f"Gateway | {len(self.apps)} cards | {len(items)} shown | {len(projects)} projects",
                     background=True)
        self._scan_async()

    def _make_page(self, key, items, cols, wrap):
        page = ttk.Frame(self.tabs)
        page.columnconfigure(0, weight=1)
        page.rowconfigure(0, weight=1)
        canvas = tk.Canvas(page, highlightthickness=0, bd=0, background=self._canvas_bg)
        canvas.grid(row=0, column=0, sticky="nsew")
        scroll = ttk.Scrollbar(page, orient="vertical", command=canvas.yview)
        scroll.grid(row=0, column=1, sticky="ns")
        canvas.configure(yscrollcommand=scroll.set)
        cards = ttk.Frame(canvas)
        win = canvas.create_window((0, 0), window=cards, anchor="nw")
        cards.bind("<Configure>", lambda e, c=canvas: c.configure(scrollregion=c.bbox("all")))
        canvas.bind("<Configure>", lambda e, c=canvas, w=win: c.itemconfigure(w, width=e.width))
        for c in range(cols + 1):
            cards.columnconfigure(c, weight=1 if c < cols else 0, uniform="gl" if c < cols else "")

        label = "All" if key == ALL_KEY else (key.title() or UNSORTED)
        self.tabs.add(page, text=f"{label} ({len(items)})")
        self._pages.append(page)
        self._canvases.append(canvas)
        self._tab_keys.append(key)

        self._pending[len(self._pages) - 1] = (cards, items, cols, wrap, self._gen)
        for w in (page, canvas, cards):
            self._register_drop(w)
            w.bind("<MouseWheel>", self._wheel, add="+")

    def _populate_page(self, index):
        job = self._pending.pop(index, None)
        if job is None:
            return
        cards, items, cols, wrap, gen = job
        if not items:
            msg = ("Drop files, folders or links here to add your first cards."
                   if not self.apps else "No cards match the current filter.")
            label = ttk.Label(cards, text=msg, padding=16)
            label.grid(row=0, column=0, sticky="w")
            self._register_drop(label)
            return
        self._fill(cards, items, 0, cols, wrap, gen)

    def _fill(self, cards, items, start, cols, wrap, gen):
        if gen != self._gen:
            return  # a newer render replaced this page
        try:
            if not cards.winfo_exists():
                return
        except tk.TclError:
            return
        end = min(start + CARD_BATCH, len(items))
        for pos in range(start, end):
            row, col = divmod(pos, cols)
            self._make_card(items[pos], row, col, wrap, cards)
        if end < len(items):
            self.parent.after(1, lambda: self._fill(cards, items, end, cols, wrap, gen))

    def _make_card(self, app, row, col, wrap, parent):
        bg = self._card_bg
        fg = contrast_fg(bg)
        # Populate this card using the existing Python field mapping before drawing it.
        self._sync_py_fields(app)
        target = self._target(app)
        card_name = str(app.get("app_name") or app.get("name") or app.get("named") or "").strip()
        if card_name == "Application":
            card_name = ""
        if not card_name:
            source = resolve_target(app.get("source_py"), self.base_dir) or target
            if source and not is_link(source) and Path(source).suffix.lower() in PY_SUFFIXES:
                fields = py_card_fields(source)
                card_name = str(fields.get("name") or "").strip()
                if not card_name:
                    try:
                        lines = Path(source).read_bytes()[:2_000_000].decode("utf-8", errors="replace").splitlines()
                        for lineno, value in _scan_fields(lines)["named"]:
                            if lines[lineno - 1][:1] not in (" ", "\t", "#") and value.strip():
                                card_name = textwrap.dedent(value).strip()
                                break
                    except OSError:
                        pass
        checked = self._fs.get(id(app)) or {}
        missing = bool(checked.get("missing"))

        card = tk.Frame(parent, bg=bg, highlightthickness=2, cursor="hand2",
                        highlightbackground=fg if app is self.selected else bg)
        self._card_widgets.setdefault(id(app), []).append(card)
        card.grid(row=row, column=col, sticky="nsew", padx=4, pady=3)
        card.columnconfigure(1, weight=1)

        card.columnconfigure(0, minsize=ICON_SIZE + 12, weight=0)   # fixed icon column on every card
        icon = self._icon(app)
        if icon is not None:
            self.icon_refs.append(icon)
            pic = tk.Label(card, image=icon, bg=bg, bd=0)
        else:
            pic = tk.Frame(card, bg=bg, width=ICON_SIZE, height=ICON_SIZE)   # blank, keeps the space
        pic.grid(row=0, column=0, rowspan=2, padx=(6, 6), pady=2)
        pic.bind("<Enter>", lambda e, a=app: self._tip_later(a), add="+")
        pic.bind("<Leave>", lambda e: self._tip_hide(), add="+")
        pic.bind("<ButtonPress>", lambda e: self._tip_hide(), add="+")

        tk.Label(card, text=card_name, bg=bg, fg=fg, anchor="w",
                 justify="left", wraplength=wrap, font=("Segoe UI", 10, "bold"), pady=0
                 ).grid(row=0, column=1, sticky="ew", padx=(6, 4), pady=(4, 0))

        if self.unlocked:
            close = tk.Label(card, text="✕", bg=bg, fg=fg, cursor="arrow", font=("Segoe UI", 9, "bold"), padx=6)
            close.grid(row=0, column=2, sticky="ne", padx=(0, 4), pady=(2, 0))
            close._is_close = True
            close.bind("<Button-1>", lambda e, a=app: self._remove(a))

        info = tk.Frame(card, bg=bg)
        info.grid(row=1, column=1, sticky="ew", padx=(6, 4), pady=(0, 3))
        line = tk.Frame(info, bg=bg)
        line.pack(anchor="w")
        tk.Label(line, text=str(self._number(app)), bg=bg, fg=fg, font=("Segoe UI", 7),
                 padx=0, pady=0).pack(side="left", padx=(0, 6))
        shown_type = str(app.get("entry_type") or (entry_type(target, checked.get("dir")) if target else ""))
        meta = [shown_type] if shown_type != "FILE" else []
        if missing:
            meta.append("MISSING")
        tk.Label(line, text="  •  ".join(meta), bg=bg, fg=fg, font=("Segoe UI", 8),
                 padx=0, pady=0).pack(side="left")
        folder = self._short_dir(target)
        if folder:
            tk.Label(line, text=folder, bg=bg, fg=fg, font=("Segoe UI", 7), pady=0).pack(side="left", padx=(8, 0))
        real = target if is_link(target) else Path(target).name
        project = str(app.get("project", "") or "").strip()
        if real or project:
            name_line = tk.Frame(info, bg=bg)
            name_line.pack(anchor="w")
            if real:
                tk.Label(name_line, text=real, bg=bg, fg=fg, anchor="w", justify="left", wraplength=wrap,
                         font=("Segoe UI", 8), padx=0, pady=0).pack(side="left")
            if project:
                tk.Label(name_line, text=project.title(), bg=bg, fg=fg, pady=0,
                         font=("Segoe UI", 7, "italic")).pack(side="left", padx=(8, 0))

        self._wire(card, app)

    # ---------------------------------------------------------- hover tooltip
    def _tip_later(self, app):
        self._tip_hide()
        self._tip_after = self.parent.after(300, lambda: self._tip_show(app))

    def _tip_click(self, app):
        """Locked single click: show the card's description next to the pointer.  It is a small
        floating window, so the layout does not move and a double click still launches the card."""
        self._tip_hide()
        self._tip_after = self.parent.after(250, lambda: self._tip_show(app, expire=8000))

    def _tip_show(self, app, expire=0):
        self._tip_after = None
        if self._tip is not None:
            return
        bg = getattr(self, "_card_bg", "#f0f0f0")
        fg = contrast_fg(bg)
        tip = tk.Toplevel(self.window)
        tip.wm_overrideredirect(True)
        try:
            tip.attributes("-topmost", True)
        except tk.TclError:
            pass
        box = tk.Frame(tip, bg=bg, highlightthickness=1, highlightbackground=fg)
        box.pack()
        desc = str(app.get("desc", "") or "").strip() or "(no description)"
        tk.Label(box, text=desc, bg=bg, fg=fg, justify="left", anchor="w", wraplength=440,
                 font=("Segoe UI", 11), padx=12, pady=8).pack()
        tip.update_idletasks()
        x = self.parent.winfo_pointerx() + 18
        y = self.parent.winfo_pointery() + 16
        x = max(0, min(x, tip.winfo_screenwidth() - tip.winfo_reqwidth() - 8))
        y = max(0, min(y, tip.winfo_screenheight() - tip.winfo_reqheight() - 8))
        tip.wm_geometry(f"+{x}+{y}")
        self._tip = tip
        if expire:
            self._tip_expire = self.parent.after(expire, self._tip_hide)

    def _tip_hide(self):
        if self._tip_after is not None:
            try:
                self.parent.after_cancel(self._tip_after)
            except Exception:
                pass
            self._tip_after = None
        if self._tip_expire is not None:
            try:
                self.parent.after_cancel(self._tip_expire)
            except Exception:
                pass
            self._tip_expire = None
        if self._tip is not None:
            try:
                self._tip.destroy()
            except tk.TclError:
                pass
            self._tip = None

    @staticmethod
    def _short_dir(target):
        if not target or is_link(target):
            return ""
        parent = str(Path(target).parent)
        return parent if len(parent) <= 38 else "…" + parent[-37:]

    def _wire(self, widget, app):
        widget.bind("<MouseWheel>", self._wheel, add="+")
        if not getattr(widget, "_is_close", False):
            widget.bind("<Button-3>", lambda e, a=app: self._context_menu(e, a))
            widget.bind("<Button-1>", lambda e, a=app: self._card_click(a), add="+")
            sequence = "<Double-Button-1>" if self.double_click else "<Button-1>"
            widget.bind(sequence, lambda e, a=app: self.launch(a), add="+")
        self._register_drop(widget)
        for child in widget.winfo_children():
            self._wire(child, app)

    # ---------------------------------------------------------- details
    def _paint_border(self, app):
        for card in (self._card_widgets.get(id(app), []) if app is not None else []):
            try:
                bg = self._card_bg
                card.configure(highlightbackground=contrast_fg(bg) if app is self.selected else bg)
            except tk.TclError:
                pass

    def _card_click(self, app):
        """Single click on a card.  Does nothing while locked.

        Selecting opens the Details area, which takes over the lower part of the window.  The
        pointer is then over that area, so the second click of a double click lands there
        instead of on the card and the card never launches.  Locked is the launcher mode:
        single click is ignored (nothing opens, nothing moves) and double click launches.
        Unlock to select cards.

        Locked: a single click shows the card's description in a small floating note (and in
        the status strip); it closes after a few seconds, on the next click, wheel or launch.
        """
        if self.unlocked:
            self._select(app)
        else:
            self._tip_click(app)
            note = str(app.get("desc", "") or "").strip() or "(no description)"
            note = " ".join(note.split())
            self._status(f"Gateway | #{self._number(app)} {app.get('app_name', '')}: "
                         + (note if len(note) <= 120 else note[:117] + "..."))

    def _select(self, app):
        if app is not self.selected and self._edit_dirty():
            if not messagebox.askyesno(self.app_title, "Discard the unsaved JSON edits?", parent=self.window):
                return
        changed = self._sync_py_fields(app)
        if changed:
            self._save()
        old, self.selected = self.selected, app
        self._paint_border(old)
        self._paint_border(app)
        if changed:
            self.render()
        else:
            self._show_details(app)
        self._status(f"Gateway | selected #{self._number(app)} {app.get('app_name', '')}")

    def _ensure_details(self):
        if str(self.details) not in [str(x) for x in self.pane.panes()]:
            self.pane.add(self.details, weight=2)

    def _close_details(self):
        self._edit_app = None
        old, self.selected = self.selected, None
        self._paint_border(old)
        if str(self.details) in [str(x) for x in self.pane.panes()]:
            self.pane.forget(self.details)

    @staticmethod
    def _set_text(widget, content):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    @staticmethod
    def _set_segments(widget, segments):
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        for text, tags in segments:
            widget.insert("end", text, tags)
        widget.configure(state="disabled")

    def _show_details(self, app):
        self._ensure_details()
        self.details_title.configure(text=f"#{self._number(app)}   {app.get('app_name', '')}")

        target = self._target(app)
        note = str(app.get("desc", "") or "").strip()
        shown_target = Path(target).name if target and not is_link(target) else target
        segments = [("FILE\n", ()), (shown_target or "(no path)", ("lnk_file",) if target else ())]
        if target and not is_link(target):
            segments += [("   ", ()), ("Explorer", ("lnk_dir",))]
        segments += [
            ("\n\nDESCRIPTION\n" + (note or "(no description)") + "\n\nJSON   ", ()),
            (str(self.store_path), ("lnk_json",)),
            ("\n" + json.dumps(app, indent=2, ensure_ascii=False), ()),
        ]
        self._set_segments(self.detail_text, segments)
        if app is not self._edit_app or not self.edit_text.edit_modified():
            self._load_edit(app)               # keeps unsaved edits across a refresh of the same card

        is_py = bool(target) and not is_link(target) and Path(target).suffix.lower() in (".py", ".pyw")
        shown = [str(t) for t in self.details_nb.tabs()]
        for frame, title in ((self.inspect_frame, "Inspect"), (self.source_frame, "Source")):
            present = str(frame) in shown
            if is_py and not present:
                self.details_nb.add(frame, text=title)
            elif not is_py and present:
                self.details_nb.forget(frame)
        if is_py:
            self._set_text(self.inspect_text, inspect_py(target))
            self._set_text(self.source_text, read_source(target))

    def _commit_project(self, _event=None):
        app = self.selected
        if app is None:
            return
        new = self.project_var.get().strip()
        if new == str(app.get("project", "") or "").strip():
            return
        app["project"] = new
        self._sync_py_fields(app)
        if self._tab_key != ALL_KEY:
            self._tab_key = new
        self._save()
        self.render()
        self._status(f"Gateway | {app.get('app_name', '')}: project set to {new}" if new
                     else f"Gateway | {app.get('app_name', '')}: project cleared (Unsorted)")

    # ---------------------------------------------------------- open links
    def _open_default(self, target):
        target = native_text(target)
        if not target:
            return
        try:
            if is_link(target):
                webbrowser.open(target)
                self._status(f"Gateway | opened link {target}")
                return
            if not Path(target).exists():
                self._status(f"Gateway | not found: {target}")
                messagebox.showerror(self.app_title, f"Not found:\n\n{target}", parent=self.window)
                return
            if os.name == "nt":
                os.startfile(target)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", target])
            else:
                subprocess.Popen(["xdg-open", target])
            self._status(f"Gateway | opened {target}")
        except Exception as exc:
            self._status(f"Gateway | could not open {target}: {exc}")
            messagebox.showerror(self.app_title, f"Could not open it.\n\n{exc}", parent=self.window)

    def _open_selected(self):
        if self.selected is not None:
            self._open_default(self._target(self.selected))

    def _open_selected_dir(self):
        if self.selected is None:
            return
        target = self._target(self.selected).strip()
        if not target or is_link(target):
            return
        path = Path(target)
        try:
            if os.name == "nt" and path.exists():
                subprocess.Popen(f'explorer /select,"{path}"')  # opens the folder with the item selected
                self._status(f"Gateway | showing {path.name} in Explorer")
            elif path.parent.exists():
                self._open_default(str(path.parent))
            else:
                self._status(f"Gateway | not found: {path.parent}")
                messagebox.showerror(self.app_title, f"Not found:\n\n{path.parent}", parent=self.window)
        except Exception as exc:
            self._status(f"Gateway | could not open the folder: {exc}")
            messagebox.showerror(self.app_title, f"Could not open the folder.\n\n{exc}", parent=self.window)

    def _open_store(self):
        if not self.store_path.exists():
            self._save()
        self._open_default(str(self.store_path))

    # ---------------------------------------------------------- icons
    def _scan_async(self, force=False):
        """Check each card's file (exists / folder / icon) on a worker thread, so slow or
        network drives never block the window. The UI only reads the finished results."""
        if self._scan_busy:
            return
        empty = {id(a) for a in self.apps if not str(a.get("desc") or "").strip()}
        todo, seen = [], set()
        for a in self.apps:
            key = id(a)
            target = self._target(a)
            wants = (key in empty and key not in self._desc_tried
                     and not is_link(target) and Path(target).suffix.lower() in PY_SUFFIXES)
            if key in seen or not (force or key not in self._fs or wants):
                continue
            seen.add(key)
            todo.append((key, target, str(a.get("icon") or "").strip(), key in empty))
        if not todo:
            return
        self._scan_busy = True
        self._last_scan = time.time()
        found: dict = {}
        descs: dict = {}      # key -> description read from a .py file ('' if none)
        self._status(f"Gateway | checking {len(todo)} file(s)...", background=True)

        def work():
            current = Path.cwd()
            for key, target, raw_icon, need in todo:
                entry = {"missing": False, "dir": False, "icon": None, "remove_icon": False}
                try:
                    if target and not is_link(target):
                        path = Path(target)
                        entry["missing"] = not path.exists()
                        entry["dir"] = path.is_dir()

                    # Check the exact icon reference first. If it is invalid, remove only
                    # that JSON field. A fallback icon is never written into gateway.json.
                    candidates = []
                    if raw_icon:
                        icon_path = Path(raw_icon)
                        # A bare file name or relative path is taken from the app's own folder.
                        if (not icon_path.is_absolute() and target and not is_link(target)
                                and (Path(target).parent / icon_path).is_file()):
                            icon_path = Path(target).parent / icon_path
                        candidates.append((icon_path, True))
                    if target and not is_link(target):
                        icon_name = Path(target).stem + ".ico"
                        candidates.extend(((Path(target).parent / icon_name, False),
                                           (current / icon_name, False),
                                           (current.parent / icon_name, False)))
                    for candidate, specified in candidates:
                        if not candidate.is_file():
                            if specified:
                                entry["remove_icon"] = True
                            continue
                        if Image is None:
                            continue  # Do not delete an existing reference without image support.
                        try:
                            with Image.open(candidate) as img:
                                img = img.convert("RGBA")
                                ratio = min(ICON_SIZE / max(1, img.width), ICON_SIZE / max(1, img.height))
                                entry["icon_image"] = img.resize(
                                    (max(1, round(img.width * ratio)), max(1, round(img.height * ratio))),
                                    Image.LANCZOS,
                                )
                            entry["icon"] = str(candidate)
                            break
                        except Exception:
                            if specified:
                                entry["remove_icon"] = True
                            continue
                except Exception:
                    pass
                found[key] = entry
                if need and target and not is_link(target) and Path(target).suffix.lower() in PY_SUFFIXES:
                    descs[key] = ""
                    if not entry["missing"] and not entry["dir"]:
                        try:
                            descs[key] = py_description(target)
                        except Exception:
                            pass

        worker = threading.Thread(target=work, daemon=True)
        worker.start()
        self.parent.after(150, lambda: self._scan_done(worker, found, descs))

    def _scan_done(self, worker, found, descs):
        if worker.is_alive():
            self.parent.after(150, lambda: self._scan_done(worker, found, descs))
            return
        plain = {"missing": False, "dir": False, "icon": None}
        changed = any(
            {field: self._fs.get(k, plain).get(field) for field in ("missing", "dir", "icon")}
            != {field: v.get(field) for field in ("missing", "dir", "icon")}
            for k, v in found.items()
        )
        self._fs.update(found)
        self._desc_tried.update(descs)
        filled = []
        missing_icons = 0
        for a in self.apps:
            checked = found.get(id(a))
            if checked is not None and checked.get("remove_icon") and "icon" in a:
                a.pop("icon")
                missing_icons += 1
            if str(a.get("desc") or "").strip():
                continue
            text = descs.get(id(a))
            if text:
                a["desc"] = text
                filled.append(str(a.get("app_name", "")))
        self._scan_busy = False
        self._retired = []
        if filled or missing_icons:
            self._save()
        first, self._first_pending = self._first_pending, False
        if changed or filled or first:
            self.render()
        self._update_mode()
        bad = sum(1 for v in found.values() if v.get("missing"))
        self._status(f"Gateway | file check done: {len(found)} checked, {bad} missing", background=True)
        if filled:
            more = " ..." if len(filled) > 3 else ""
            self._status(f"Gateway | description filled from .py for {len(filled)} card(s): "
                         + ", ".join(filled[:3]) + more)
        self._scan_async()  # anything added while scanning

    def _icon(self, app):
        if Image is None or ImageTk is None:
            return None
        checked = self._fs.get(id(app)) or {}
        path = checked.get("icon")
        if not path:
            return None
        if path in self._icon_cache:
            return self._icon_cache[path]
        photo = None
        img = checked.get("icon_image")
        if img is not None:
            try:
                photo = ImageTk.PhotoImage(img, master=self.parent)
            except Exception:
                pass
        self._icon_cache[path] = photo
        return photo

    # ---------------------------------------------------------- actions
    def launch(self, app):
        self._tip_hide()
        target = self._target(app).strip()
        name = app.get("app_name", target)
        if not target:
            self._status(f"Gateway | cannot launch {name}: this card has no target")
            messagebox.showerror(self.app_title, "This card has no target.", parent=self.window)
            return
        self._status(f"Gateway | launching {name}...")
        try:
            if is_link(target):
                webbrowser.open(target)
            else:
                path = Path(target)
                if not path.exists():
                    self._status(f"Gateway | cannot launch {name}: not found: {path}")
                    messagebox.showerror(self.app_title, f"Not found:\n\n{path}", parent=self.window)
                    return
                cwd = str(path if path.is_dir() else path.parent)
                if path.suffix.lower() in (".py", ".pyw"):
                    if getattr(sys, "frozen", False):    # sys.executable would be this Gateway itself
                        raise RuntimeError("This Gateway is compiled, so it cannot run Python source. Compile the app first.")
                    subprocess.Popen([sys.executable, str(path)], cwd=cwd)
                elif os.name == "nt":
                    os.startfile(str(path))  # type: ignore[attr-defined]
                elif sys.platform == "darwin":
                    subprocess.Popen(["open", str(path)])
                else:
                    subprocess.Popen(["xdg-open", str(path)])
        except Exception as exc:
            self._status(f"Gateway | could not launch {name}: {exc}")
            messagebox.showerror(self.app_title, f"Could not launch {name}.\n\n{exc}", parent=self.window)
            return
        app["last_run"] = datetime.now().astimezone().isoformat(timespec="seconds")
        app["run_count"] = int(app.get("run_count", 0) or 0) + 1
        self._save()
        if self.sort_var.get() in ("Recent", "Most used"):
            self.render()
        self._status(f"Gateway | launched {name} (run {app['run_count']})")

    def _context_menu(self, event, app):
        menu = tk.Menu(self.window, tearoff=False)
        menu.add_command(label="Open", command=lambda: self.launch(app))
        menu.add_separator()
        menu.add_command(label="Rename…", command=lambda: self._edit(app, "app_name", "Card name:"))
        menu.add_command(label="Project…", command=lambda: self._edit(app, "project", "Project (becomes a sub-tab; empty = Unsorted):"))
        menu.add_command(label="Description…", command=lambda: self._edit(app, "desc", "Description:"))
        menu.add_separator()
        menu.add_command(label="Remove", command=lambda: self._remove(app))
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    def _edit(self, app, key, prompt):
        value = simpledialog.askstring(self.app_title, prompt, initialvalue=str(app.get(key, "") or ""),
                                       parent=self.window)
        label = {"app_name": "name", "desc": "description", "project": "project"}.get(key, key)
        if value is None:
            self._status(f"Gateway | {label} edit cancelled")
            return
        app[key] = value.strip()
        self._sync_py_fields(app)
        if key == "project" and self._tab_key != ALL_KEY:
            self._tab_key = app[key]
        self._save()
        self.render()
        self._status(f"Gateway | {label} of {app.get('app_name', '')} set to '{app[key]}'" if app[key]
                     else f"Gateway | {label} of {app.get('app_name', '')} cleared")

    def _remove(self, app):
        if messagebox.askyesno(self.app_title,
                               f"Remove this card from Gateway?\n\n{app.get('app_name', '')}\n"
                               "(The file itself is not touched.)",
                               parent=self.window):
            if app is self.selected:
                self._close_details()
            self.apps = [a for a in self.apps if a is not app]
            self._save()
            self.render()
            self._status(f"Gateway | removed {app.get('app_name', '')} (file not touched)")
        else:
            self._status("Gateway | remove cancelled")


# ---------------------------------------------------------------- entry points
def attach(parent, context=None, **kwargs):
    context = context if isinstance(context, dict) else {}
    kwargs.setdefault("status_bar", context.get("status_bar", True))
    return GatewayController(
        parent,
        app_title=context.get("app_title", "Gateway"),
        status_callback=context.get("status_callback"),
        **kwargs,
    )



# ---------------------------------------------------------------- standalone mode
# Everything below runs only when this file is started on its own
# (python gateway_controller.py).  GatewayController and attach() above are not
# touched, and nothing here runs when Gateway is embedded in another app.
#
# Standalone tabs:  Notes, Gateway, Config, UI Choices  (+ About, which ui_choices
# adds itself).  Every shared module is optional: if ui_theme / ui_choices are
# missing or fail, that part is skipped and the rest still opens.

# SHARED_PATHS = (r"C:\shared\cc_theme", r"C:\shared\cc_lib", r"C:\shared\code")
CONFIG_DEFAULTS = {
    "store_path": "",
    "dev_search": True,
    "dev_name": "gateway.devel.json",
    "gateway_file": "",
    "gateway_recent": [],
    "window_width": 980,
    "window_height": 640,
    "ui_theme_name": "Graphite",
    "ui_density": "Normal",
    "last_tab": "Gateway",
}


def _optional_import(name):
    try:
        return __import__(name)
    except Exception:
        return None


def _read_config(path):
    config = dict(CONFIG_DEFAULTS)
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                config.update(data)
    except Exception:
        pass
    return config


def _write_config(path, config):
    try:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)
        return True
    except Exception:
        return False


def _size(value, default, low, high):
    try:
        return max(low, min(int(float(str(value).strip())), high))
    except (TypeError, ValueError):
        return default


def _store_override(config):
    """The card store chosen on the Config tab, or None for the default next to the program."""
    text = str(config.get("store_path", "") or "").strip()
    if not text:
        return None
    try:
        path = Path(text).expanduser()
        return path if path.parent.is_dir() else None
    except Exception:
        return None


def _select_tab(notebook, text):
    try:
        for tab_id in notebook.tabs():
            if notebook.tab(tab_id, "text") == text:
                notebook.select(tab_id)
                return True
    except Exception:
        pass
    return False


def _tab_unavailable(tab, name, reason):
    ttk.Label(tab, text=f"{name} is unavailable: {reason}", padding=14, wraplength=700,
              justify="left").pack(anchor="nw")


def _standalone_notes(tab, colors, notebook):
    """Scrollable Notes page with live tab links, matching the application's Notes style."""
    from tkinter import font as tkfont

    tab.columnconfigure(0, weight=1)
    tab.rowconfigure(0, weight=1)
    options = {}
    if colors.get("field"):
        options["background"] = colors["field"]
    if colors.get("fg"):
        options["foreground"] = colors["fg"]
    body = tk.Text(tab, wrap="word", padx=16, pady=12, relief="flat", borderwidth=0,
                   highlightthickness=0, insertwidth=0, cursor="arrow", takefocus=0, **options)
    scroll = ttk.Scrollbar(tab, orient="vertical", command=body.yview)
    body.configure(yscrollcommand=scroll.set)
    body.grid(row=0, column=0, sticky="nsew")
    scroll.grid(row=0, column=1, sticky="ns")

    base = tkfont.nametofont("TkDefaultFont")
    size = int(base.cget("size"))
    bigger = lambda n: size + n if size > 0 else size - n
    title_font = base.copy()
    title_font.configure(size=bigger(4), weight="bold")
    head_font = base.copy()
    head_font.configure(size=bigger(1), weight="bold", underline=True)
    body._notes_fonts = (title_font, head_font)
    body.tag_configure("title", font=title_font, spacing3=8)
    body.tag_configure("body", spacing3=6)
    try:
        r, g, b = (v >> 8 for v in tab.winfo_rgb(options.get("background", tab.cget("background"))))
        dark_background = (0.299 * r + 0.587 * g + 0.114 * b) < 128
    except tk.TclError:
        dark_background = True
    body.tag_configure("link", font=head_font,
                       foreground="#6cb6ff" if dark_background else "#0645ad",
                       spacing1=10, spacing3=3)
    counter = [0]

    def title(value):
        body.insert("end", value + "\n", ("title",))

    def paragraph(value):
        body.insert("end", value + "\n", ("body",))

    def link(value, tab_name):
        counter[0] += 1
        tag = f"notes_link_{counter[0]}"
        body.insert("end", value + "\n", ("link", tag))
        body.tag_bind(tag, "<Button-1>", lambda _e, n=tab_name: _select_tab(notebook, n))
        body.tag_bind(tag, "<Enter>", lambda _e: body.configure(cursor="hand2"))
        body.tag_bind(tag, "<Leave>", lambda _e: body.configure(cursor="arrow"))

    title("What this application does")
    paragraph(
        "Gateway is a launcher for files, folders and web links. It displays cards in a scrolling "
        "grid and organizes them by project. Double-click a card to open its target. "
        "Click an underlined section title below to open the corresponding application tab."
    )

    link("Gateway - adding files, folders and links", "Gateway")
    paragraph(
        "Click Unlock before making changes. Drop files or folders onto Gateway, or click Add... "
        "to choose files. Use Link... for an http or https web address. "
        "A dropped item is not added twice when its path is already stored. "
        "If drag and drop is unavailable, use the buttons instead."
    )

    link("Gateway - launching and organizing cards", "Gateway")
    paragraph(
        "While locked, double-click a card to launch its file, open its folder or visit its link. "
        "Use the project tabs to see a single project, or All to see every card. "
        "Project tab names are displayed in title case. The Search box filters cards, "
        "Sort changes their order, and Recent lets you launch a previously opened item. "
        "Hover over a card icon to read its description."
    )

    link("Gateway - editing and removing a card", "Gateway")
    paragraph(
        "Unlock, then right-click a card for Open, Rename, Project, Description and Remove. "
        "Projects create their own tabs; an empty project is shown under Unsorted. "
        "The X on an unlocked card also removes it, after confirmation. "
        "Removing a card does not delete its source file."
    )

    link("Gateway - details and Python inspection", "Gateway")
    paragraph(
        "While unlocked, click a card to open the lower details pane. Details shows the "
        "description, saved record and links to the source file, its folder and the JSON store. "
        "For Python files, Inspect lists recognized fields and imports; Source shows the file text. "
        "The lower pane can be closed without removing the card. The project dropdown is no longer present."
    )

    link("Gateway - Python fields and displayed names", "Gateway")
    paragraph(
        "For Python files, Gateway reads the first recognized project, name and description "
        "assignments and copies their values into the card when it is added or selected, "
        "and when its record is edited. These source values can replace card-field edits. "
        "Displayed file names omit a leading cpc_ or cc_ prefix; the actual source file "
        "name and path are unchanged."
    )

    link("Gateway - editing JSON records", "Gateway")
    paragraph(
        "Open a card's lower details pane and choose Edit JSON. Make changes to the "
        "record and click Save, or press Ctrl+S. The editor requires a valid JSON object. "
        "Revert reloads the saved card record. Python project, name and description "
        "fields are synchronized from the source file when the record is saved. "
        "Gateway asks before discarding unsaved edits when you change cards or close details."
    )

    link("Config - choosing the card store", "Config")
    paragraph(
        "Gateway normally stores its cards in gateway.json beside the program. "
        "Config lets you choose another JSON card-store path. Click Choose... to browse, "
        "then Save to retain the setting. The selected store takes effect the next time "
        "Gateway starts. Leave the path empty to use the default store."
    )

    link("UI Choices - theme and window settings", "UI Choices")
    paragraph(
        "Use UI Choices to adjust the theme, density and window dimensions when the "
        "shared appearance component is available. The application remembers its window "
        "settings and last selected tab in its own configuration."
    )

    title("Storage and status")
    paragraph(
        "Card records include their target paths and usage information. File checks run "
        "in the background so slow drives do not block the window. Missing files are "
        "reported in the Gateway status information. Optional tkinterdnd2 enables drag "
        "and drop; Pillow supplies additional image and icon support."
    )

    def block_edit(event):  # read-only, but still selectable / copyable / scrollable
        if (event.state & 0x4) and event.keysym.lower() in ("c", "a"):
            return None
        if event.keysym in ("Up", "Down", "Left", "Right", "Prior", "Next", "Home", "End"):
            return None
        return "break"

    body.bind("<Key>", block_edit)
    body.bind("<<Paste>>", lambda _e: "break")
    body.bind("<<Cut>>", lambda _e: "break")


def _dev_file_controls(tab, config, save, get_controller=None):
    """Development-file options (current file, search on/off, NAME) and the gateway.json <-> NAME
    copy, built into `tab`.  Shared by the standalone Config tab and by the Config... button that
    an unlocked Gateway shows when it is embedded in another program."""
    tab.columnconfigure(0, weight=1)
    # ---- development file: which file is in use, search on/off, the NAME to look for
    def controller():
        try:
            return get_controller() if get_controller else None
        except Exception:
            return None

    top = tab.winfo_toplevel()
    dev = ttk.LabelFrame(tab, text="Development file", padding=10)
    dev.grid(row=1, column=0, sticky="ew", padx=10, pady=6)
    dev.columnconfigure(1, weight=1)
    search_var = tk.BooleanVar(value=bool(config.get("dev_search", True)))
    name_var = tk.StringVar(value=_dev_file_name(config.get("dev_name") or DEV_NAME))
    current_var, kind_var, dev_note = tk.StringVar(), tk.StringVar(), tk.StringVar()
    ttk.Label(dev, text="Current file:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
    ttk.Entry(dev, textvariable=current_var, state="readonly").grid(row=0, column=1, sticky="ew", pady=3)
    ttk.Label(dev, textvariable=kind_var, width=12).grid(row=0, column=2, padx=(8, 0), pady=3)
    ttk.Checkbutton(dev, text="Search for the development file first (when found it is used instead of "
                              f"{STORE_NAME})", variable=search_var).grid(
        row=1, column=0, columnspan=3, sticky="w", pady=3)
    ttk.Label(dev, text="Development file name:").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=3)
    ttk.Entry(dev, textvariable=name_var).grid(row=2, column=1, sticky="ew", pady=3)
    ttk.Label(dev, textvariable=dev_note, wraplength=720, justify="left").grid(
        row=4, column=0, columnspan=3, sticky="w", pady=(4, 0))

    # ---- copy between gateway.json and NAME, whichever file is in use
    cp = ttk.LabelFrame(tab, text=f"Copy between {STORE_NAME} and the development file", padding=10)
    cp.grid(row=2, column=0, sticky="ew", padx=10, pady=6)
    cp.columnconfigure(0, weight=1)
    cp.columnconfigure(1, weight=1)
    mode_var = tk.StringVar(value="update")
    to_dev_var, to_gw_var, cp_paths, cp_note = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar()
    ttk.Radiobutton(cp, text="Update: add new cards, update matching cards (matched by file path), keep the rest",
                    value="update", variable=mode_var).grid(row=0, column=0, columnspan=2, sticky="w", pady=2)
    ttk.Radiobutton(cp, text="Overwrite: replace everything in the target file (the old file is kept as .bak)",
                    value="overwrite", variable=mode_var).grid(row=1, column=0, columnspan=2, sticky="w", pady=2)
    ttk.Label(cp, textvariable=cp_paths, wraplength=720, justify="left").grid(
        row=3, column=0, columnspan=2, sticky="w", pady=(6, 0))
    ttk.Label(cp, textvariable=cp_note, wraplength=720, justify="left").grid(
        row=4, column=0, columnspan=2, sticky="w", pady=(4, 0))

    def typed_name():
        return _dev_file_name(name_var.get())

    def show_current(*_args):
        name = typed_name()
        c = controller()
        if c is not None:
            current_var.set(str(c.store_path))
            kind_var.set("Development" if c.dev_active else "Default")
        else:
            path, is_dev = find_store()
            current_var.set(str(path))
            kind_var.set("Development" if is_dev else "Default")
        gateway, devfile = locate_stores(name)
        to_dev_var.set(f"{STORE_NAME}  ->  {name}")
        to_gw_var.set(f"{name}  ->  {STORE_NAME}")
        cp_paths.set(f"{STORE_NAME}: {gateway}" + ("" if gateway.is_file() else "  (not found)")
                     + f"\n{name}: {devfile}" + ("" if devfile.is_file() else "  (not found - copying to it creates it)"))

    def apply_dev(*_args):
        raw = name_var.get().strip()
        name = _dev_file_name(raw)
        notes = []
        if not raw:
            notes.append(f"No name given, using {name}.")
        elif name != raw:
            notes.append(f"Only the file name is used: {name}.")
        if name.casefold() == STORE_NAME.casefold():
            notes.append(f"{name} is the default file, so there is no separate development file to search for.")
        name_var.set(name)
        config["dev_search"], config["dev_name"] = bool(search_var.get()), name
        set_dev_options(config["dev_search"], name)
        if name.casefold() != STORE_NAME.casefold():
            remember_file(config, locate_stores(name)[1])     # the development file goes into the recent list
        save()
        c = controller()
        if c is not None:
            c.refresh()
        show_current()
        gf_show()
        notes.append("Development file search is " + ("on." if config["dev_search"] else "off.")
                     + (f" Looking for {name} beside the program, then in the folder above."
                        if config["dev_search"] else f" Using {STORE_NAME}."))
        dev_note.set(" ".join(notes))

    ttk.Button(dev, text="Apply and reload", command=apply_dev).grid(row=2, column=2, padx=(8, 0), pady=3)
    ttk.Button(dev, text="Reload now", command=lambda: (controller() and controller().refresh(),
                                                        show_current())).grid(row=3, column=2, padx=(8, 0), pady=3)

    def do_copy(direction):
        name = typed_name()
        gateway, devfile = locate_stores(name)
        source, target = (gateway, devfile) if direction == "to_dev" else (devfile, gateway)
        if path_key(str(source)) == path_key(str(target)):
            messagebox.showwarning("Gateway", f"Both names point to the same file ({source.name}); nothing was copied.",
                                   parent=top)
            return
        if not source.is_file():
            messagebox.showwarning(
                "Gateway", f"{source.name} was not found, so nothing was copied.\n\nLooked in:\n"
                           + "\n".join(f"  {d}" for d in _store_dirs()), parent=top)
            cp_note.set(f"Nothing copied: {source.name} not found.")
            return
        mode, existed = mode_var.get(), target.is_file()
        try:
            result = copy_store(source, target, mode)
        except Exception as exc:
            messagebox.showwarning("Gateway", f"Nothing was written to {target.name}.\n\n{exc}", parent=top)
            cp_note.set(f"Nothing written to {target.name}: {exc}")
            return
        if mode == "overwrite":
            text = (f"Overwrote {target.name} with {result['added']} card(s) from {source.name}"
                    + (f" (previous file kept as {target.name}.bak)." if existed else " (new file created)."))
        else:
            text = (f"Updated {target.name} from {source.name}: {result['added']} added, {result['updated']} updated, "
                    f"{result['unchanged']} unchanged, {result['kept']} kept (not in {source.name})"
                    + ("." if existed else " (new file created)."))
        cp_note.set(text)
        c = controller()
        if c is not None:
            c.refresh()
        show_current()

    ttk.Button(cp, textvariable=to_dev_var, command=lambda: do_copy("to_dev")).grid(
        row=2, column=0, sticky="w", pady=(6, 0))
    ttk.Button(cp, textvariable=to_gw_var, command=lambda: do_copy("to_gateway")).grid(
        row=2, column=1, sticky="w", pady=(6, 0))
    # ---- gateway file: location (a chosen file or the automatic lookup), mode, recent files
    gf = ttk.LabelFrame(tab, text="Gateway file: location, mode and recent files", padding=10)
    gf.grid(row=3, column=0, sticky="ew", padx=10, pady=6)
    gf.columnconfigure(1, weight=1)
    loc_var, gf_mode_var, gf_note = tk.StringVar(), tk.StringVar(), tk.StringVar()
    ttk.Label(gf, text="Location:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
    ttk.Entry(gf, textvariable=loc_var, state="readonly").grid(row=0, column=1, sticky="ew", pady=3)
    ttk.Label(gf, text="Mode:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
    mode_row = ttk.Frame(gf)
    mode_row.grid(row=1, column=1, columnspan=3, sticky="w", pady=3)
    ttk.Label(gf, text="Recent files:").grid(row=2, column=0, sticky="nw", padx=(0, 8), pady=3)
    recent_box = tk.Listbox(gf, height=5, exportselection=False)
    recent_box.grid(row=2, column=1, sticky="ew", pady=3)
    ttk.Label(gf, textvariable=gf_note, wraplength=720, justify="left").grid(
        row=3, column=0, columnspan=4, sticky="w", pady=(4, 0))
    ttk.Label(gf, wraplength=720, justify="left", text=(
        "How the file is chosen:\n"
        f"- App mode ('Search for the development file first' off): {STORE_NAME} is used, found beside the "
        "program, then in the folder above it.\n"
        "- Developer mode ('Search for the development file first' on): the development file is used when "
        "it is found in those same places; its NAME (normally contains 'devel', e.g. gateway.devel.json) is "
        "set above under 'Development file name'. If it is not found, "
        f"{STORE_NAME} is used. The file bar shows the name while Developer mode is on.\n"
        "- A file picked with Choose... or from the recent list overrides both modes until you press "
        "Automatic.\n"
        "- Recent files lists the files you switched to or left, and the development file whenever it is "
        "set or in use (marked [development]).")).grid(
        row=4, column=0, columnspan=4, sticky="w", pady=(6, 0))

    def gf_show(*_args):
        loc_var.set(STORE_FILE or "(automatic: beside the program, then in the folder above it)")
        gf_mode_var.set("dev" if DEV_SEARCH else "app")
        recent_box.delete(0, "end")
        for item in recent_files(config):
            recent_box.insert("end", item + ("   [development]" if _is_dev_file(item) else "")
                              + ("" if Path(item).is_file() else "   (missing)"))

    def gf_apply(path, create=False):
        c = controller()
        if c is not None:
            c._set_file(path, create=create)
        else:
            set_store_file(path)
            config["gateway_file"] = STORE_FILE
            if path:
                remember_file(config, path)
            save()
        show_current()
        gf_show()

    def gf_choose():
        start = Path(STORE_FILE) if STORE_FILE else find_store()[0]
        picked = filedialog.asksaveasfilename(
            parent=top, title="Gateway file",
            initialdir=str(start.parent) if start.parent.is_dir() else str(Path.home()),
            initialfile=start.name, defaultextension=".json",
            filetypes=(("JSON", "*.json"), ("All files", "*.*")), confirmoverwrite=False)
        if picked:
            gf_apply(picked, create=True)

    def gf_use_recent():
        chosen = recent_box.curselection()
        if not chosen:
            gf_note.set("Select a file in the recent list first.")
            return
        gf_apply(recent_files(config)[chosen[0]], create=False)

    def gf_set_mode():
        developer = gf_mode_var.get() == "dev"
        search_var.set(developer)
        c = controller()
        if c is not None:
            c.set_mode(developer)
        else:
            apply_mode(config, save, developer)
        show_current()
        gf_show()
        gf_note.set(("Developer" if developer else "App") + " mode."
                    + (" A chosen file is in use; click Automatic to use the mode lookup." if STORE_FILE else ""))

    ttk.Radiobutton(mode_row, text=f"App mode ({STORE_NAME})", value="app", variable=gf_mode_var,
                    command=gf_set_mode).pack(side="left", padx=(0, 12))
    ttk.Radiobutton(mode_row, text="Developer mode (the development file when found)", value="dev",
                    variable=gf_mode_var, command=gf_set_mode).pack(side="left")
    ttk.Button(gf, text="Choose...", command=gf_choose).grid(row=0, column=2, padx=(8, 0), pady=3)
    ttk.Button(gf, text="Automatic", command=lambda: gf_apply("")).grid(row=0, column=3, padx=(6, 0), pady=3)
    ttk.Button(gf, text="Use selected", command=gf_use_recent).grid(row=2, column=2, columnspan=2, padx=(8, 0), pady=3, sticky="n")

    name_var.trace_add("write", lambda *_a: show_current())
    tab.bind("<Map>", show_current, add="+")
    tab.bind("<Map>", lambda _e: (search_var.set(DEV_SEARCH), gf_show()), add="+")
    show_current()
    gf_show()


def _standalone_config(tab, config, save, get_controller=None):
    tab.columnconfigure(0, weight=1)
    box = ttk.LabelFrame(tab, text="Gateway", padding=10)
    box.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
    box.columnconfigure(1, weight=1)
    store_var = tk.StringVar(value=str(default_store()))
    note_var = tk.StringVar(value=f"{STORE_NAME} is read from beside the program, or the folder above it.")
    ttk.Label(box, text="Card store (JSON):").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
    ttk.Entry(box, textvariable=store_var, state="readonly").grid(row=0, column=1, sticky="ew", pady=3)

    def choose():
        start = default_store()
        picked = filedialog.asksaveasfilename(
            title="Card store",
            initialdir=str(start.parent) if start.parent.is_dir() else str(Path.home()),
            initialfile=start.name,
            defaultextension=".json",
            filetypes=(("JSON", "*.json"), ("All files", "*.*")),
            confirmoverwrite=False,
        )
        if picked:
            store_var.set(picked)

    def save_clicked():
        config["store_path"] = store_var.get().strip()
        save()
        note_var.set("Saved. The new store is used the next time Gateway starts.")

    ttk.Button(box, text="Choose...", command=choose, state="disabled").grid(row=0, column=2, padx=(8, 0), pady=3)
    ttk.Button(box, text="Save", command=save_clicked, state="disabled").grid(row=0, column=3, padx=(6, 0), pady=3)
    ttk.Label(box, textvariable=note_var).grid(row=1, column=0, columnspan=4, sticky="w", pady=(4, 0))

    _dev_file_controls(tab, config, save, get_controller)


def main():
    # for shared in SHARED_PATHS:
    #     if os.path.isdir(shared) and shared not in sys.path:
    #         sys.path.insert(0, shared)
    theme = _optional_import("cpc_ui_theme")
    choices = _optional_import("cpc_ui_choices")
    config_path = app_dir() / f"{app_stem()}.json"     # standalone settings, beside the program
    config = _read_config(config_path)
    set_dev_options(config.get("dev_search", True), config.get("dev_name"))
    set_store_file(config.get("gateway_file"))

    try:
        from tkinterdnd2 import TkinterDnD
        root = TkinterDnD.Tk()
    except Exception:
        root = tk.Tk()
    root.withdraw()
    root.title("Gateway")
    root.geometry(
        f"{_size(config.get('window_width'), 980, 700, 7680)}x"
        f"{_size(config.get('window_height'), 640, 500, 4320)}"
    )

    colors = {}
    if theme is not None:
        try:
            config["ui_theme_name"] = theme.normalize_theme_name(config.get("ui_theme_name"))
            config["ui_density"] = theme.normalize_density_name(config.get("ui_density"))
            palette = theme.apply_theme(root, config["ui_theme_name"], density=config["ui_density"])
            colors = dict(palette) if isinstance(palette, dict) else {}
        except Exception:
            colors = {}
        try:
            theme.apply_app_icon(root, __file__)
        except Exception:
            pass

    panel = {}

    def current_tab():
        try:
            return str(notebook.tab(notebook.select(), "text") or "")
        except Exception:
            return ""

    def save_config(*_args):
        try:
            if root.state() == "normal":
                config["window_width"] = _size(root.winfo_width(), 980, 700, 7680)
                config["window_height"] = _size(root.winfo_height(), 640, 500, 4320)
            controller = panel.get("controller")
            if controller is not None:
                name, density = str(controller.theme_var.get()), str(controller.density_var.get())
                if theme is not None:
                    name, density = theme.normalize_theme_name(name), theme.normalize_density_name(density)
                config["ui_theme_name"], config["ui_density"] = name, density
            config["last_tab"] = current_tab() or config.get("last_tab", "Gateway")
        except Exception:
            pass
        return _write_config(config_path, config)

    def on_apply(*_args):
        controller = panel.get("controller")
        try:
            width = _size(controller.window_width_var.get(), 980, 700, 7680)
            height = _size(controller.window_height_var.get(), 640, 500, 4320)
            controller.window_width_var.set(str(width))
            controller.window_height_var.set(str(height))
            config["window_width"], config["window_height"] = width, height
            root.geometry(f"{width}x{height}")
        except Exception:
            pass
        try:
            if theme is not None and controller is not None:
                name = theme.normalize_theme_name(controller.theme_var.get())
                density = theme.normalize_density_name(controller.density_var.get())
                theme.apply_theme(root, name, density=density)
        except Exception:
            pass
        save_config()

    status = tk.StringVar(value="Ready")
    notebook = ttk.Notebook(root)
    ttk.Label(root, textvariable=status, anchor="w", padding=(8, 3)).pack(side="bottom", fill="x")
    notebook.pack(fill="both", expand=True)

    notes_tab = ttk.Frame(notebook)
    gateway_tab = ttk.Frame(notebook)
    config_tab = ttk.Frame(notebook)
    ui_choices_tab = ttk.Frame(notebook)
    # cpc_notes inserts Notes first once all application tabs are available.
    notebook.add(gateway_tab, text="Gateway")
    notebook.add(config_tab, text="Config")
    notebook.add(ui_choices_tab, text="UI Choices")

    for name, tab, build in (
        ("Gateway", gateway_tab, lambda: panel.__setitem__("gateway", GatewayController(
            gateway_tab, app_title="Gateway", status_callback=status.set,
            status_bar=False, manage_title=True, title_base="Gateway",
            dev_config=config, dev_save=save_config))),
        ("Config", config_tab, lambda: _standalone_config(config_tab, config, save_config,
                                                         lambda: panel.get("gateway"))),
    ):
        try:
            build()
        except Exception as exc:
            _tab_unavailable(tab, name, exc)

    if choices is None:
        _tab_unavailable(ui_choices_tab, "UI Choices", "cpc_ui_choices.py could not be loaded")
    else:
        try:  # ui_choices adds the About tab itself, after this one
            panel["controller"] = choices.attach(
                ui_choices_tab,
                window=root,
                config=config,
                save_callback=save_config,
                on_apply=on_apply,
                embedded=False,
                host_context={
                    "app_file": __file__,
                    "file_name": Path(__file__).name,
                    "app_name": "Gateway",
                    "config_file": config_path.name,
                    "identity_locked": True,
                },
                app_name="Gateway",
                default_window=(980, 640),
            )
        except Exception as exc:
            _tab_unavailable(ui_choices_tab, "UI Choices", exc)

    notes_renderer = _optional_import("cpc_notes")
    if notes_renderer is not None:
        try:
            panel["refresh_notes"] = notes_renderer.attach(
                notebook, "gateway_controller", config, directory=app_dir()
            )
        except Exception as exc:
            notebook.insert(0, notes_tab, text="Notes")
            _standalone_notes(notes_tab, colors, notebook)
            status.set(f"Notes renderer unavailable: {exc}")
    else:
        notebook.insert(0, notes_tab, text="Notes")
        _standalone_notes(notes_tab, colors, notebook)

    _select_tab(notebook, str(config.get("last_tab", "") or "Gateway"))

    def close():
        save_config()
        try:
            root.destroy()
        except tk.TclError:
            pass

    root.protocol("WM_DELETE_WINDOW", close)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()