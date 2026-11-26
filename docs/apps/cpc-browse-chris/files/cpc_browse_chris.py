# browse_chris.py  https://bmulti.github.io/portfolio/
# -*- coding: utf-8 -*-
"""Browse Chris - source/file browser and launcher.
Modern Browse Chris using the canonical cc_theme desktop shell:
independent local JSON config, shared UI Choices, shared Gateway, syntax-coloured
file preview, standard cc_treeviews browsing/publishing, same-stem icon, and standalone/embedded entry points.
No chris_VC dependency is required.
"""
from pathlib import Path
import sys

x_path = Path(r"X:\cc_lib")
if x_path.is_dir() and str(x_path) not in sys.path:
    sys.path.append(str(x_path))
    
shared_path = Path(__file__).resolve().parent.parent
if str(shared_path) not in sys.path:
    sys.path.insert(0, str(shared_path))
    
# for p in (
#         # r"C:\shared\cc_theme", 
#         r"C:\shared\cc_lib",
#         # r"C:\shared\code"):
#     if p not in sys.path: sys.path.insert(0, p)

named = 'Browse Chris Explorer'
version = "56"
project = "Python"
description = "Source File Checker Browser"

further = """
Browse files in a configured folder, inspect source text without running it,
filter results, and copy, back up or launch selected files. Notes contains a
linked guide to Browse, Preview, Config, UI Choices, About and Gateway.
"""

# import json as _cc_json
# from pathlib import Path as _cc_Path
# import sys as _cc_sys


import ast
import builtins
import hashlib
import html
import io
import json
import keyword
import os
import platform
import re
import shutil
import subprocess
import sys
import threading
import time
import tokenize
import tkinter as tk
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_TITLE = "Browse Chris"
VERSION = version
CONFIG_FILE = "cpc_browse_chris.json"

# Optional application registration: useful on the full mrBmulti installation,
# harmless when the common registry is not installed.
try:
    from cpc_File_Register import FileRegister
    FileRegister.init(__file__, "Python utility for browsing and managing files", VERSION)
except Exception:
    FileRegister = None

try:
    from gateway_controller import GatewayController
except Exception:
    GatewayController = None


import cpc_ui_choices as ui_choices

try:
    import cpc_notes
except Exception:
    cpc_notes = None

try:
    from cpc_ui_theme import (
        apply_theme,
        normalize_theme_name,
        theme_names,
        density_names,
        normalize_density_name,
        apply_app_icon,
        theme_palette,
    )
except Exception:
    def normalize_theme_name(value):
        return str(value or "Graphite")

    def normalize_density_name(value):
        return str(value or "Normal")

    def theme_names():
        return ("Graphite",)

    def density_names():
        return ("Compact", "Normal", "Spacious")

    def theme_palette(_name):
        return {
            "bg": "#ececec",
            "fg": "#111111",
            "field": "#ffffff",
            "selected": "#4a6984",
            "selected_fg": "#ffffff",
        }

    def apply_theme(master, name, density="Normal"):
        return theme_palette(name)

    def apply_app_icon(master, file_path):
        icon = Path(file_path).resolve().with_suffix(".ico")
        if icon.is_file():
            try:
                master.iconbitmap(default=str(icon))
            except Exception:
                pass

try:
    from cpc_ui_state import load_json_dict, save_json_dict, select_tab_by_text, current_tab_text
except Exception:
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

    def current_tab_text(notebook):
        try:
            return notebook.tab(notebook.select(), "text")
        except Exception:
            return ""

    def select_tab_by_text(notebook, text):
        if not text:
            return False
        try:
            for tab_id in notebook.tabs():
                if notebook.tab(tab_id, "text") == text:
                    notebook.select(tab_id)
                    return True
        except Exception:
            pass
        return False


try:
    import cpc_treeviews
except Exception:
    cpc_treeviews = None


TREEVIEW_IMPORT_ERROR = ""
try:
    from cpc_treeviews import (
        build_treeview,
        insert_row,
        export_treeview_html,
        publish_treeview_htmltree
    )
except Exception as exc:
    TREEVIEW_IMPORT_ERROR = str(exc)
    build_treeview = None
    insert_row = None
    export_treeview_html = None
    publish_treeview_htmltree = None

try:
    from cc_htmltreepub import HtmlTree
except Exception:
    HtmlTree = None



class BrowseChris:
    DEFAULTS = {
        "directory": "",
        "backup_directory": "",
        "extension": ".py",
        "time_period": "All dates",
        "include_subdirs": False,
        "name_prefix": "",
        "search_text": "",
        "dir_history": [],
        "file_history": [],
        "last_record_id": "",
        "last_tab": "Browse",
        "selected_tab": 0,
        "sort_column": "modified",
        "sort_descending": True,
        "ui_theme_name": "Graphite",
        "ui_density": "Normal",
        "language": "en",
        "window_width": 1400,
        "window_height": 760,
        "html_publish_directory": "",
        "html_publish_title": "Browse Chris Files",
        "html_publish_named": "Browse Chris",
        "html_publish_document": "Current visible Browse Chris file list",
        "html_publish_selected_only": False,
    }

    EXTENSION_CHOICES = (
        "All files", ".py", ".pyw", ".pyx", ".md", ".txt", ".json",
        ".html", ".htm", ".xml", ".css", ".js", ".ts", ".csv", ".tsv",
        ".bat", ".cmd", ".ps1", ".sh", ".sql", ".ini", ".cfg", ".toml",
        ".yaml", ".yml", ".log", ".exe",
    )
    TIME_CHOICES = (
        "All dates",
        "Today",
        "Yesterday",
        "Last 1 hour",
        "Last 2 hours",
        "Last 4 hours",
        "Last 6 hours",
        "Last 8 hours",
        "Last 12 hours",
        "Last 18 hours",
        "Last 24 hours",
        "Last 34 hours",
        "Last 48 hours",
        "Last 72 hours",
        "Last 3 days",
        "Last 7 days",
        "Last 14 days",
        "Last 30 days",
        "Last 60 days",
        "Last 90 days",
        "Last 180 days",
        "Last 365 days",
    )

    TV_FILES = {
        "title": "Browse Chris Files",
        "columns": (
            "self_run", "class_name", "version", "modified", "size", "filename", "path",
        ),
        "labels": [
            "Self Run", "Principal Class", "Version", "Last Modified", "Size", "Filename", "Path",
        ],
        "widths": [70, 165, 70, 145, 85, 190, 340],
        "minwidths": [55, 80, 55, 110, 65, 100, 140],
        "aligns": ["center", "w", "center", "center", "e", "w", "w"],
        "sorts": {"modified": "datetime", "size": "size"},
        "stretch": [False, True, False, False, False, True, True],
    }

    TV_PUBLISHED = {
        "title": "Browse Chris Published Files",
        "columns": ("filename", "kind", "modified", "size", "path"),
        "labels": ["File", "Type", "Last Modified", "Size", "Path"],
        "widths": [230, 70, 145, 85, 360],
        "minwidths": [110, 55, 110, 65, 140],
        "aligns": ["w", "center", "center", "e", "w"],
        "sorts": {"modified": "datetime", "size": "size"},
        "stretch": [True, False, False, False, True],
    }

    PREVIEW_MAX_BYTES = 1_500_000
    PREVIEW_TEXT_EXTS = {
        ".py", ".pyw", ".pyx", ".txt", ".md", ".markdown", ".json",
        ".html", ".htm", ".xml", ".css", ".js", ".ts", ".jsx", ".tsx",
        ".csv", ".tsv", ".bat", ".cmd", ".ps1", ".sh", ".sql", ".ini",
        ".cfg", ".conf", ".toml", ".yaml", ".yml", ".log", ".rtf",
    }

    def __init__(self, master, embedded=False, host_context=None):
        self.master = master
        self.embedded = bool(embedded)
        self.host_context = host_context or {}
        self.host_frame = master

        self.show_gateway = True if not self.embedded else bool(self.host_context.get("show_gateway", True))
        self.show_ui_choices = True if not self.embedded else bool(self.host_context.get("show_ui_choices", True))

        self.script_dir = Path(__file__).resolve().parent
        self.config_path = self.script_dir / CONFIG_FILE
        self.config = dict(self.DEFAULTS)
        self._load_config()
        for key, value in self.DEFAULTS.items():
            if key not in self.config:
                self.config[key] = list(value) if isinstance(value, list) else value

        self.ui_theme_name = normalize_theme_name(self.config.get("ui_theme_name", "Graphite"))
        self.ui_density = normalize_density_name(self.config.get("ui_density", "Normal"))
        self.config["ui_theme_name"] = self.ui_theme_name
        self.config["ui_density"] = self.ui_density

        width, height = self._validated_window_size()
        if not self.embedded:
            try:
                self.master.geometry(f"{width}x{height}")
                self.master.minsize(900, 600)
            except (tk.TclError, AttributeError):
                pass
            self.colors = apply_theme(self.master, self.ui_theme_name, density=self.ui_density)
            apply_app_icon(self.master, __file__)
        else:
            self.colors = dict(
                self.host_context.get("colors")
                or theme_palette(self.host_context.get("theme_name", self.ui_theme_name))
            )

        self.directory_var = tk.StringVar(master=self.master, value=self._initial_directory())
        self.backup_directory_var = tk.StringVar(master=self.master, value=self._initial_backup_directory())
        self.extension_var = tk.StringVar(master=self.master, value=self._normalise_extension(self.config.get("extension", ".py")))
        self.time_period_var = tk.StringVar(master=self.master, value=self._normalise_time_period(self.config.get("time_period", "All dates")))
        self.include_subdirs_var = tk.BooleanVar(master=self.master, value=bool(self.config.get("include_subdirs", False)))
        self.name_prefix_var = tk.StringVar(master=self.master, value=str(self.config.get("name_prefix", "") or ""))
        self.search_var = tk.StringVar(master=self.master, value=str(self.config.get("search_text", "") or ""))
        self.status_var = tk.StringVar(master=self.master, value="Ready")
        self.config_save_status_var = tk.StringVar(master=self.master, value="")
        self.selected_path_var = tk.StringVar(master=self.master, value="")
        self.ui_theme_var = tk.StringVar(master=self.master, value=self.ui_theme_name)
        self.ui_density_var = tk.StringVar(master=self.master, value=self.ui_density)
        self.window_width_var = tk.StringVar(master=self.master, value=str(width))
        self.window_height_var = tk.StringVar(master=self.master, value=str(height))
        self.ui_theme_status_var = tk.StringVar(master=self.master, value="")
        self.html_publish_directory_var = tk.StringVar(
            master=self.master,
            value=str(self.config.get("html_publish_directory", "") or self.script_dir / "tree_reports"),
        )
        self.html_publish_title_var = tk.StringVar(
            master=self.master, value=str(self.config.get("html_publish_title", "Browse Chris Files") or "Browse Chris Files")
        )
        self.html_publish_named_var = tk.StringVar(
            master=self.master, value=str(self.config.get("html_publish_named", "Browse Chris") or "Browse Chris")
        )
        self.html_publish_document_var = tk.StringVar(
            master=self.master,
            value=str(self.config.get("html_publish_document", "Current visible Browse Chris file list") or "Current visible Browse Chris file list"),
        )
        self.html_publish_selected_only_var = tk.BooleanVar(
            master=self.master, value=bool(self.config.get("html_publish_selected_only", False))
        )
        self.html_publish_status_var = tk.StringVar(master=self.master, value="Ready")
        # Forward existing status messages without changing their displays.
        for status_var in (self.status_var, self.config_save_status_var,
                           self.ui_theme_status_var, self.html_publish_status_var):
            status_var.trace_add("write", lambda *_args, var=status_var: self._log_status(var.get()))
        self._log_status(f"{APP_TITLE} started")

        self.notebook = None
        self.browse_tab = None
        self.preview_tab = None
        self.html_tab = None
        self.config_tab = None
        self.ui_choices_tab = None
        self.gateway_tab = None
        self.gateway_controller = None
        self.ui_choices_controller = None
        self.refresh_notes = None
        self.file_tree = None
        self.preview_text = None
        self.quick_preview_text = None
        self.preview_title_var = tk.StringVar(master=self.master, value="No file selected")
        self.preview_meta_var = tk.StringVar(master=self.master, value="")
        self.preview_kind_var = tk.StringVar(master=self.master, value="")
        self._preview_path = None
        self._preview_loaded_mtime_ns = None
        self._records_by_iid = {}
        self.current_selected_path = ""
        self._last_scan_stats = {}
        self._last_scan_excluded = {}
        self._scan_token = 0
        self.published_tree = None
        self._published_by_iid = {}
        self.html_tree = None

        self._build_in(self.host_frame)
        # _cc_prepare_window(self.master, {**globals(), "app": self}, notebook=self.notebook)
        if not self.embedded:
            try:
                self.master.protocol("WM_DELETE_WINDOW", self.close)
            except (tk.TclError, AttributeError):
                pass

    # ------------------------------------------------------------------
    # Configuration / shell
    # ------------------------------------------------------------------
    def _load_config(self):
        # browse_chris.json is now the single application config/state file.
        loaded = load_json_dict(self.config_path, self.DEFAULTS)
        if isinstance(loaded, dict):
            self.config = loaded

    def _initial_directory(self):
        value = str(self.config.get("directory", "") or "").strip()
        if value:
            return value
        return str(self.script_dir)

    def _initial_backup_directory(self):
        value = str(self.config.get("backup_directory", "") or "").strip()
        if value:
            return value
        return str(self.script_dir / "backups")

    @staticmethod
    def _normalise_extension(value):
        value = str(value or "").strip()
        if not value or value.lower() in ("all", "*", "*.*", "all files"):
            return "All files"
        if not value.startswith("."):
            value = "." + value
        return value.lower()

    def _normalise_time_period(self, value):
        text = str(value or "All dates").strip()
        return text if text in self.TIME_CHOICES else "All dates"

    def _validated_window_size(self):
        try:
            width = int(self.config.get("window_width", 1400))
            height = int(self.config.get("window_height", 760))
        except (TypeError, ValueError):
            width, height = 1400, 760
        width = width if 900 <= width <= 7680 else 1400
        height = height if 600 <= height <= 4320 else 760
        self.config["window_width"] = width
        self.config["window_height"] = height
        return width, height

    def sync_config_to_dict(self):
        self.config["directory"] = self.directory_var.get().strip()
        self.config["backup_directory"] = self.backup_directory_var.get().strip()
        self.config["extension"] = self.extension_var.get().strip() or ".py"
        self.config["time_period"] = self.time_period_var.get().strip() or "All dates"
        self.config["include_subdirs"] = bool(self.include_subdirs_var.get())
        self.config["name_prefix"] = self.name_prefix_var.get().strip()
        self.config["search_text"] = self.search_var.get()
        self.config["html_publish_directory"] = self.html_publish_directory_var.get().strip()
        self.config["html_publish_title"] = self.html_publish_title_var.get().strip() or "Browse Chris Files"
        self.config["html_publish_named"] = self.html_publish_named_var.get().strip() or "Browse Chris"
        self.config["html_publish_document"] = self.html_publish_document_var.get().strip()
        self.config["html_publish_selected_only"] = bool(self.html_publish_selected_only_var.get())
        self.config["ui_theme_name"] = normalize_theme_name(self.ui_theme_var.get())
        self.config["ui_density"] = normalize_density_name(self.ui_density_var.get())
        if self.current_selected_path:
            self.config["last_record_id"] = self.current_selected_path
        if self.notebook is not None:
            try:
                self.config["selected_tab"] = self.notebook.index(self.notebook.select())
                self.config["last_tab"] = current_tab_text(self.notebook)
            except tk.TclError:
                pass
        if not self.embedded:
            try:
                self.config["window_width"] = min(max(int(self.master.winfo_width()), 900), 7680)
                self.config["window_height"] = min(max(int(self.master.winfo_height()), 600), 4320)
            except Exception:
                pass

    def save_config(self, *_args, **_kwargs):
        self.sync_config_to_dict()
        if save_json_dict(self.config_path, self.config):
            return True
        try:
            messagebox.showerror(
                APP_TITLE,
                f"Could not save {CONFIG_FILE}.",
                parent=self.master.winfo_toplevel(),
            )
        except Exception:
            pass
        return False

    def shutdown(self):
        self.save_config()

    def save_config_from_button(self):
        """Save settings and give visible confirmation next to the save button."""
        if self.save_config():
            self.config_save_status_var.set(f"Saved {CONFIG_FILE}")
        else:
            self.config_save_status_var.set(f"Could not save {CONFIG_FILE}")

    def close(self):
        self.shutdown()
        if self.embedded:
            return
        try:
            self.master.destroy()
        except tk.TclError:
            pass

    def _set_title_status(self, text=""):
        if text and text != self.status_var.get():
            self._log_status(text)
        if self.embedded:
            return
        title = APP_TITLE if not text else f"{APP_TITLE} — {text}"
        try:
            self.master.title(title)
        except (tk.TclError, AttributeError):
            pass

    def _build_in(self, container):
        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)

        self.browse_tab = ttk.Frame(self.notebook)
        self.preview_tab = ttk.Frame(self.notebook)
        self.html_tab = ttk.Frame(self.notebook)
        self.config_tab = ttk.Frame(self.notebook)
        self.ui_choices_tab = ttk.Frame(self.notebook)
        self.gateway_tab = ttk.Frame(self.notebook)

        self.notebook.add(self.browse_tab, text="Browse")
        self.notebook.add(self.preview_tab, text="Preview")
        self.notebook.add(self.html_tab, text="HTML Publish")
        self.notebook.add(self.config_tab, text="Config")
        if self.show_ui_choices:
            self.notebook.add(self.ui_choices_tab, text="UI Choices")
        if self.show_gateway:
            self.notebook.add(self.gateway_tab, text="Gateway")

        self._build_browse_tab()
        self._build_preview_tab()
        self._build_html_tab()
        self._build_config_tab()
        # UI Choices and Gateway are constructed only when opened, so neither
        # shared panel can delay the first window paint.
        # Gateway is initialized only when its tab is opened.  This keeps
        # application startup responsive when a large card store is configured.

        # Shared Notes is inserted after the initial window paint, not during startup.
        # The renderer uses live tab widgets for navigation and the common language setting.
        if cpc_notes is not None:
            self.master.after(250, self._attach_notes)

        self.notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)
        last_tab = str(self.config.get("last_tab", "") or "").strip()
        # Do not auto-load the Gateway on startup; it may take a long time.
        restored = select_tab_by_text(self.notebook, last_tab) if last_tab != "Gateway" else False
        if not restored:
            try:
                selected = int(self.config.get("selected_tab", 0))
                if not (0 <= selected < len(self.notebook.tabs())):
                    selected = 0
                if self.notebook.tab(self.notebook.tabs()[selected], "text") == "Gateway":
                    selected = 0
                self.notebook.select(selected)
            except Exception:
                self.notebook.select(0)
        # The initial scan can inspect many files or a network folder.
        # Do not perform it before the application window has appeared.
        self.master.after(50, self.refresh)

    def _attach_notes(self):
        if cpc_notes is not None and self.refresh_notes is None:
            try:
                self.refresh_notes = cpc_notes.attach(
                    self.notebook, "cpc_browse_chris", self.config, directory=self.script_dir
                )
            except Exception as exc:
                self.status_var.set(f"Notes unavailable: {exc}")

    def ui(self):
        """Compatibility entry point: the modern UI is built in __init__."""
        self.refresh()
        return self

    def _load_ui_choices(self):
        if self.ui_choices_controller is not None or getattr(self, "_ui_choices_loading", False) or getattr(self, "_ui_choices_error", False):
            return
        self._ui_choices_loading = True
        try:
            self._build_ui_choices_tab()
        finally:
            self._ui_choices_loading = False

    def _load_gateway(self):
        if self.gateway_controller is not None or getattr(self, "_gateway_loading", False):
            return
        self._gateway_loading = True
        try:
            self.gateway_controller = GatewayController(
                self.gateway_tab, APP_TITLE, status_callback=self._set_title_status
            )
        except Exception as exc:
            ttk.Label(self.gateway_tab, text=f"Gateway unavailable: {exc}", padding=12).pack(anchor="w")
        finally:
            self._gateway_loading = False

    def _on_tab_changed(self, _event=None):
        if self.notebook is None:
            return
        selected_text = current_tab_text(self.notebook)
        if selected_text == "Preview":
            self._refresh_preview(force=False)
        if selected_text == "HTML Publish":
            self.refresh_published_files()
        if selected_text == "UI Choices" and self.show_ui_choices and self.ui_choices_controller is None and not getattr(self, "_ui_choices_loading", False):
            self.master.after_idle(self._load_ui_choices)
        if selected_text == "Gateway":
            if self.gateway_controller is None and GatewayController is not None:
                # Defer construction beyond the tab-change callback so the new
                # tab can paint before Gateway reads its card store.
                self.master.after_idle(self._load_gateway)
            elif self.gateway_controller is not None:
                try:
                    self.gateway_controller.refresh()
                except Exception:
                    pass
        self.save_config()

    # ------------------------------------------------------------------
    # Browse tab
    # ------------------------------------------------------------------
    def _build_browse_tab(self):
        tab = self.browse_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(2, weight=1)

        location = ttk.Frame(tab, padding=(10, 10, 10, 4))
        location.grid(row=0, column=0, sticky="ew")
        location.columnconfigure(1, weight=1)
        ttk.Label(location, text="Folder:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        self.directory_combo = ttk.Combobox(location, textvariable=self.directory_var)
        self.directory_combo.grid(row=0, column=1, sticky="ew")
        self.directory_combo["values"] = tuple(self.config.get("dir_history", []))
        self.directory_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        self.directory_combo.bind("<Return>", lambda e: self.refresh())
        ttk.Button(location, text="Up", command=self.go_up).grid(row=0, column=2, padx=(8, 0))
        ttk.Button(location, text="Browse…", command=self.choose_directory).grid(row=0, column=3, padx=(6, 0))
        self.scan_button = ttk.Button(location, text="Scan", command=self.refresh)
        self.scan_button.grid(row=0, column=4, padx=(6, 0))

        filters = ttk.Frame(tab, padding=(10, 4, 10, 6))
        filters.grid(row=1, column=0, sticky="ew")
        filters.columnconfigure(7, weight=1)
        ttk.Label(filters, text="Type:").grid(row=0, column=0, sticky="w")
        ext_combo = ttk.Combobox(filters, textvariable=self.extension_var, values=self.EXTENSION_CHOICES, state="readonly", width=11)
        ext_combo.grid(row=0, column=1, sticky="w", padx=(5, 12))
        ext_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Label(filters, text="Modified:").grid(row=0, column=2, sticky="w")
        period_combo = ttk.Combobox(filters, textvariable=self.time_period_var, values=self.TIME_CHOICES, state="readonly", width=18)
        period_combo.grid(row=0, column=3, sticky="w", padx=(5, 12))
        period_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Checkbutton(filters, text="Include subfolders", variable=self.include_subdirs_var, command=self.refresh).grid(row=0, column=4, sticky="w", padx=(0, 12))
        ttk.Label(filters, text="Prefix:").grid(row=0, column=5, sticky="w")
        prefix = ttk.Entry(filters, textvariable=self.name_prefix_var, width=15)
        prefix.grid(row=0, column=6, sticky="w", padx=(5, 12))
        prefix.bind("<Return>", lambda e: self.refresh())
        ttk.Label(filters, text="Search:").grid(row=0, column=7, sticky="e", padx=(0, 5))
        search = ttk.Entry(filters, textvariable=self.search_var, width=28)
        search.grid(row=0, column=8, sticky="ew")
        search.bind("<Return>", lambda e: self.refresh())
        ttk.Button(filters, text="×", width=3, command=self.clear_search).grid(row=0, column=9, padx=(4, 0))
        ttk.Button(filters, text="Reset Filters", command=self.reset_filters).grid(row=0, column=10, padx=(6, 0))

        # File table and buttons above; the source preview runs across the page
        # bottom and takes about one third of the height.
        body = ttk.Panedwindow(tab, orient="vertical")
        body.grid(row=2, column=0, sticky="nsew")
        upper = ttk.Frame(body)
        upper.columnconfigure(0, weight=1)
        upper.rowconfigure(0, weight=1)
        preview_pane = ttk.LabelFrame(body, text="Selected Python file preview", padding=6)
        body.add(upper, weight=2)
        body.add(preview_pane, weight=1)
        tree_frame = ttk.Frame(upper)
        tree_frame.grid(row=0, column=0, sticky="nsew", padx=10)

        self._sash_placed = False

        def place_sash(event):
            if self._sash_placed or event.height < 200:
                return
            self._sash_placed = True
            height = event.height
            body.after(50, lambda: body.sashpos(0, int(height * 2 / 3)))

        body.bind("<Configure>", place_sash)

        if build_treeview is None:
            ttk.Label(
                tree_frame,
                text=f"File table unavailable: {TREEVIEW_IMPORT_ERROR}",
                padding=12,
            ).pack(anchor="w")
            self.file_tree = None
        else:
            self.file_tree = build_treeview(
                tree_frame,
                self.TV_FILES,
                owner=self,
                caller="Browse Chris Files",
                on_select=self.on_row_selected,
                on_double=lambda _event: self.run_selected(),
                tooltip=True,
                hscroll=True,
                pack=True,
            )

        self._build_quick_preview(preview_pane)

        bottom = ttk.Frame(upper, padding=(10, 7, 10, 10))
        bottom.grid(row=1, column=0, sticky="ew")
        bottom.columnconfigure(1, weight=1)
        ttk.Label(bottom, text="Selected:").grid(row=0, column=0, sticky="w", padx=(0, 6))
        selected_entry = ttk.Entry(bottom, textvariable=self.selected_path_var, state="readonly")
        selected_entry.grid(row=0, column=1, columnspan=8, sticky="ew")

        buttons = ttk.Frame(bottom)
        buttons.grid(row=1, column=0, columnspan=9, sticky="ew", pady=(7, 0))
        ttk.Button(buttons, text="Run / Open", command=self.run_selected).pack(side="left")
        ttk.Button(buttons, text="Open Natively", command=self.open_selected_natively).pack(side="left", padx=(6, 0))
        ttk.Button(buttons, text="Backup Selected", command=self.backup_selected_file).pack(side="left", padx=(6, 0))
        ttk.Button(buttons, text="Copy To…", command=self.download_selected).pack(side="left", padx=(6, 0))
        ttk.Button(buttons, text="Open Folder", command=self.open_source_dir).pack(side="left", padx=(6, 0))
        ttk.Label(buttons, textvariable=self.status_var).pack(side="left", padx=(16, 0))

    # ------------------------------------------------------------------
    # Preview tab
    # ------------------------------------------------------------------
    def _build_preview_tab(self):
        tab = self.preview_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(2, weight=1)

        head = ttk.Frame(tab, padding=(10, 10, 10, 4))
        head.grid(row=0, column=0, sticky="ew")
        head.columnconfigure(0, weight=1)
        ttk.Label(head, textvariable=self.preview_title_var, font=("Segoe UI", 11, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        actions = ttk.Frame(head)
        actions.grid(row=0, column=1, sticky="e")
        ttk.Button(actions, text="Refresh Preview", command=lambda: self._refresh_preview(force=True)).pack(side="left")
        ttk.Button(actions, text="Run / Open", command=self.run_selected).pack(side="left", padx=(6, 0))
        ttk.Button(actions, text="Open Natively", command=self.open_selected_natively).pack(side="left", padx=(6, 0))
        ttk.Button(actions, text="Open Folder", command=self.open_selected_folder).pack(side="left", padx=(6, 0))

        meta = ttk.Frame(tab, padding=(10, 0, 10, 6))
        meta.grid(row=1, column=0, sticky="ew")
        meta.columnconfigure(0, weight=1)
        ttk.Label(meta, textvariable=self.preview_meta_var).grid(row=0, column=0, sticky="w")
        ttk.Label(meta, textvariable=self.preview_kind_var).grid(row=0, column=1, sticky="e", padx=(12, 0))

        body = ttk.Frame(tab, padding=(10, 0, 10, 10))
        body.grid(row=2, column=0, sticky="nsew")
        body.columnconfigure(0, weight=1)
        body.rowconfigure(0, weight=1)

        self.preview_text = tk.Text(
            body,
            wrap="none",
            undo=False,
            borderwidth=0,
            highlightthickness=1,
            padx=8,
            pady=7,
            font=("Consolas", 10),
        )
        self.preview_text.grid(row=0, column=0, sticky="nsew")
        yscroll = ttk.Scrollbar(body, orient="vertical", command=self.preview_text.yview)
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll = ttk.Scrollbar(body, orient="horizontal", command=self.preview_text.xview)
        xscroll.grid(row=1, column=0, sticky="ew")
        self.preview_text.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        self.preview_text.bind("<Control-a>", self._preview_select_all)
        self._configure_preview_tags()
        self._set_preview(None)

    def _preview_select_all(self, _event=None):
        if self.preview_text is not None:
            self.preview_text.tag_add("sel", "1.0", "end-1c")
        return "break"

    @staticmethod
    def _hex_luminance(value):
        try:
            value = str(value).lstrip("#")
            if len(value) == 3:
                value = "".join(ch * 2 for ch in value)
            r, g, b = int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16)
            return (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
        except Exception:
            return 1.0

    def _preview_palette(self):
        field = self.colors.get("field", "#ffffff")
        fg = self.colors.get("fg", "#111111")
        dark = self._hex_luminance(field) < 0.45
        if dark:
            return {
                "background": field,
                "foreground": fg,
                "keyword": "#7db7ff",
                "builtin": "#61d6d6",
                "string": "#d6b57a",
                "comment": "#79b879",
                "number": "#c99cff",
                "operator": "#d5d5d5",
                "definition": "#ffd866",
                "decorator": "#ff8fb3",
                "tag": "#7db7ff",
                "attribute": "#61d6d6",
                "heading": "#ffd866",
                "link": "#7db7ff",
                "code": "#d6b57a",
                "special": "#c99cff",
            }
        return {
            "background": field,
            "foreground": fg,
            "keyword": "#0033aa",
            "builtin": "#007777",
            "string": "#9a4d00",
            "comment": "#2f7d32",
            "number": "#6a1b9a",
            "operator": "#333333",
            "definition": "#8a5a00",
            "decorator": "#a00050",
            "tag": "#0033aa",
            "attribute": "#007777",
            "heading": "#7a4f00",
            "link": "#005bbb",
            "code": "#9a4d00",
            "special": "#6a1b9a",
        }

    def _configure_preview_tags(self):
        if self.preview_text is None:
            return
        palette = self._preview_palette()
        selected = self.colors.get("selected", "#4a6984")
        selected_fg = self.colors.get("selected_fg", "#ffffff")
        try:
            self.preview_text.configure(
                background=palette["background"],
                foreground=palette["foreground"],
                insertbackground=palette["foreground"],
                selectbackground=selected,
                selectforeground=selected_fg,
                highlightbackground=self.colors.get("bg", "#cccccc"),
                highlightcolor=selected,
            )
        except tk.TclError:
            pass
        for tag in (
            "keyword", "builtin", "string", "comment", "number", "operator",
            "definition", "decorator", "tag", "attribute", "heading", "link",
            "code", "special",
        ):
            options = {"foreground": palette[tag]}
            if tag in ("keyword", "definition", "heading"):
                options["font"] = ("Consolas", 10, "bold")
            if tag == "comment":
                options["font"] = ("Consolas", 10, "italic")
            self.preview_text.tag_configure(tag, **options)

    @staticmethod
    def _looks_textual(raw, suffix):
        if suffix.lower() in BrowseChris.PREVIEW_TEXT_EXTS:
            return True
        if not raw:
            return True
        sample = raw[:8192]
        if b"\x00" in sample:
            return False
        printable = 0
        for byte in sample:
            if byte in (9, 10, 13) or 32 <= byte <= 126 or byte >= 128:
                printable += 1
        return printable / max(len(sample), 1) >= 0.85

    @staticmethod
    def _decode_preview(raw):
        if raw.startswith(b"\xef\xbb\xbf"):
            return raw.decode("utf-8-sig", errors="replace"), "UTF-8 BOM"
        try:
            return raw.decode("utf-8"), "UTF-8"
        except UnicodeDecodeError:
            try:
                return raw.decode("cp1252"), "Windows-1252"
            except UnicodeDecodeError:
                return raw.decode("utf-8", errors="replace"), "UTF-8/replaced"

    def _set_preview(self, path):
        self._preview_path = Path(path) if path else None
        self._preview_loaded_mtime_ns = None
        self._refresh_preview(force=True)

    def _refresh_preview(self, force=False):
        if self.preview_text is None:
            return
        path = self._preview_path
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")
        self._clear_preview_syntax_tags()

        if path is None:
            self.preview_title_var.set("No file selected")
            self.preview_meta_var.set("Select a row in Browse to preview its contents.")
            self.preview_kind_var.set("")
            self.preview_text.insert("1.0", "Select a file in the Browse tab.\n")
            self.preview_text.configure(state="disabled")
            return

        path = Path(path)
        self.preview_title_var.set(path.name)
        if not path.is_file():
            self.preview_meta_var.set(str(path))
            self.preview_kind_var.set("Unavailable")
            self.preview_text.insert("1.0", "FILE NOT AVAILABLE\n\n" + str(path))
            self.preview_text.configure(state="disabled")
            return

        try:
            stat = path.stat()
        except OSError as exc:
            self.preview_meta_var.set(str(path))
            self.preview_kind_var.set("Unavailable")
            self.preview_text.insert("1.0", f"Could not inspect file:\n\n{exc}")
            self.preview_text.configure(state="disabled")
            return

        try:
            with path.open("rb") as fh:
                raw = fh.read(self.PREVIEW_MAX_BYTES + 1)
        except OSError as exc:
            self.preview_meta_var.set(str(path))
            self.preview_kind_var.set("Read error")
            self.preview_text.insert("1.0", f"Could not preview file:\n\n{exc}")
            self.preview_text.configure(state="disabled")
            return

        truncated = len(raw) > self.PREVIEW_MAX_BYTES
        raw = raw[:self.PREVIEW_MAX_BYTES]
        modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        self.preview_meta_var.set(f"{path}   •   {modified}   •   {stat.st_size:,} bytes")

        if not self._looks_textual(raw, path.suffix):
            self.preview_kind_var.set("Binary / unsupported preview")
            self.preview_text.insert(
                "1.0",
                "Preview is limited to text and source-code files.\n\n"
                f"File: {path}\nSize: {stat.st_size:,} bytes\nModified: {modified}\n",
            )
            self.preview_text.configure(state="disabled")
            self._preview_loaded_mtime_ns = stat.st_mtime_ns
            return

        text, encoding = self._decode_preview(raw)
        if truncated:
            text += f"\n\n--- preview truncated at {self.PREVIEW_MAX_BYTES / 1_000_000:.1f} MB ---\n"
        self.preview_text.insert("1.0", text)
        kind = self._highlight_preview(path, text)
        suffix_label = kind or (path.suffix.lower().lstrip(".").upper() if path.suffix else "Text")
        self.preview_kind_var.set(f"{suffix_label}   •   {encoding}   •   {text.count(chr(10)) + 1:,} lines")
        self.preview_text.configure(state="disabled")
        self._preview_loaded_mtime_ns = stat.st_mtime_ns

    def _clear_preview_syntax_tags(self):
        if self.preview_text is None:
            return
        for tag in (
            "keyword", "builtin", "string", "comment", "number", "operator",
            "definition", "decorator", "tag", "attribute", "heading", "link",
            "code", "special",
        ):
            self.preview_text.tag_remove(tag, "1.0", "end")

    def _tag_span(self, tag, start, end):
        if self.preview_text is None or start == end:
            return
        self.preview_text.tag_add(tag, start, end)

    @staticmethod
    def _tk_index(line, column):
        return f"{max(1, int(line))}.{max(0, int(column))}"

    def _highlight_preview(self, path, text):
        suffix = path.suffix.lower()
        if suffix in (".py", ".pyw", ".pyx"):
            self._highlight_python(text)
            return "Python"
        if suffix == ".json":
            self._highlight_json(text)
            return "JSON"
        if suffix in (".html", ".htm", ".xml"):
            self._highlight_markup(text)
            return "HTML" if suffix in (".html", ".htm") else "XML"
        if suffix in (".md", ".markdown"):
            self._highlight_markdown(text)
            return "Markdown"
        if suffix in (".bat", ".cmd", ".ps1", ".sh"):
            self._highlight_script(text, suffix)
            return {".bat": "Batch", ".cmd": "Command", ".ps1": "PowerShell", ".sh": "Shell"}[suffix]
        if suffix in (".js", ".jsx", ".ts", ".tsx", ".css", ".sql"):
            self._highlight_generic_code(text, suffix)
            return suffix.lstrip(".").upper()
        return "Text"

    def _highlight_python(self, text):
        try:
            stream = io.StringIO(text)
            tokens = tokenize.generate_tokens(stream.readline)
            previous_significant = None
            for tok in tokens:
                ttype, value, start, end, _line = tok
                start_i = self._tk_index(*start)
                end_i = self._tk_index(*end)
                tag = None
                if ttype == tokenize.COMMENT:
                    tag = "comment"
                elif ttype == tokenize.STRING:
                    tag = "string"
                elif ttype == tokenize.NUMBER:
                    tag = "number"
                elif ttype == tokenize.OP:
                    tag = "operator"
                    if value == "@":
                        tag = "decorator"
                elif ttype == tokenize.NAME:
                    if previous_significant in ("def", "class"):
                        tag = "definition"
                    elif keyword.iskeyword(value):
                        tag = "keyword"
                    elif hasattr(builtins, value):
                        tag = "builtin"
                if tag:
                    self._tag_span(tag, start_i, end_i)
                if ttype not in (tokenize.INDENT, tokenize.DEDENT, tokenize.NL, tokenize.NEWLINE, tokenize.ENCODING):
                    if ttype != tokenize.COMMENT:
                        previous_significant = value
        except (tokenize.TokenError, IndentationError, SyntaxError):
            # Incomplete files are still previewable; colour what regex can safely recognise.
            pass
        for match in re.finditer(r"(?m)^\s*@[^\n]+", text):
            self._tag_offsets("decorator", text, match.start(), match.end())

    def _tag_offsets(self, tag, text, start_offset, end_offset):
        start_line = text.count("\n", 0, start_offset) + 1
        line_start = text.rfind("\n", 0, start_offset) + 1
        start_col = start_offset - line_start
        end_line = text.count("\n", 0, end_offset) + 1
        end_line_start = text.rfind("\n", 0, end_offset) + 1
        end_col = end_offset - end_line_start
        self._tag_span(tag, self._tk_index(start_line, start_col), self._tk_index(end_line, end_col))

    def _highlight_json(self, text):
        token_re = re.compile(
            r'"(?:\\.|[^"\\])*"(?=\s*:)|"(?:\\.|[^"\\])*"|-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b|\b(?:true|false|null)\b'
        )
        for match in token_re.finditer(text):
            value = match.group(0)
            if value.startswith('"'):
                remainder = text[match.end():]
                tag = "definition" if re.match(r"\s*:", remainder) else "string"
            elif value in ("true", "false", "null"):
                tag = "keyword"
            else:
                tag = "number"
            self._tag_offsets(tag, text, match.start(), match.end())

    def _highlight_markup(self, text):
        for match in re.finditer(r"<!--[\s\S]*?-->", text):
            self._tag_offsets("comment", text, match.start(), match.end())
        for match in re.finditer(r"</?[A-Za-z][^>]*>", text):
            self._tag_offsets("tag", text, match.start(), match.end())
            raw = match.group(0)
            for attr in re.finditer(r"\s+([A-Za-z_:][-\w:.]*)(?=\s*=)", raw):
                a_start = match.start() + attr.start(1)
                a_end = match.start() + attr.end(1)
                self._tag_offsets("attribute", text, a_start, a_end)
            for quoted in re.finditer(r"(['\"])(.*?)\1", raw):
                q_start = match.start() + quoted.start()
                q_end = match.start() + quoted.end()
                self._tag_offsets("string", text, q_start, q_end)

    def _highlight_markdown(self, text):
        for match in re.finditer(r"(?m)^\s{0,3}#{1,6}\s+.*$", text):
            self._tag_offsets("heading", text, match.start(), match.end())
        for match in re.finditer(r"(?m)^\s*>.*$", text):
            self._tag_offsets("comment", text, match.start(), match.end())
        for match in re.finditer(r"```[\s\S]*?```|`[^`\n]+`", text):
            self._tag_offsets("code", text, match.start(), match.end())
        for match in re.finditer(r"!?\[[^\]]*\]\([^\)]+\)", text):
            self._tag_offsets("link", text, match.start(), match.end())
        for match in re.finditer(r"(?m)^\s*(?:[-*+]\s+|\d+\.\s+)", text):
            self._tag_offsets("special", text, match.start(), match.end())

    def _highlight_script(self, text, suffix):
        if suffix in (".bat", ".cmd"):
            comment_re = r"(?im)^\s*(?:rem\b|::).*$"
            variable_re = r"%[^%\n]+%|![^!\n]+!"
        elif suffix == ".ps1":
            comment_re = r"(?m)#.*$"
            variable_re = r"\$[A-Za-z_][\w:]*"
        else:
            comment_re = r"(?m)#.*$"
            variable_re = r"\$\{?\w+\}?"
        for match in re.finditer(comment_re, text):
            self._tag_offsets("comment", text, match.start(), match.end())
        for match in re.finditer(variable_re, text):
            self._tag_offsets("special", text, match.start(), match.end())
        for match in re.finditer(r"(['\"])(?:\\.|(?!\1).)*\1", text):
            self._tag_offsets("string", text, match.start(), match.end())

    def _highlight_generic_code(self, text, suffix):
        if suffix == ".css":
            keywords = ("@media", "@import", "@supports", "!important")
            comment_re = r"/\*[\s\S]*?\*/"
        elif suffix == ".sql":
            keywords = (
                "select", "from", "where", "join", "left", "right", "inner", "outer", "on",
                "insert", "into", "update", "delete", "create", "drop", "alter", "table",
                "group", "by", "order", "having", "as", "and", "or", "not", "null", "values",
            )
            comment_re = r"--.*$|/\*[\s\S]*?\*/"
        else:
            keywords = (
                "const", "let", "var", "function", "class", "return", "if", "else", "for", "while",
                "switch", "case", "break", "continue", "import", "export", "from", "new", "async",
                "await", "try", "catch", "finally", "throw", "extends", "interface", "type", "public",
                "private", "protected", "static", "true", "false", "null", "undefined",
            )
            comment_re = r"//.*$|/\*[\s\S]*?\*/"
        for match in re.finditer(comment_re, text, flags=re.M | re.I):
            self._tag_offsets("comment", text, match.start(), match.end())
        for match in re.finditer(r"(['\"])(?:\\.|(?!\1).)*\1", text):
            self._tag_offsets("string", text, match.start(), match.end())
        if keywords:
            kw_re = r"(?i)\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b"
            for match in re.finditer(kw_re, text):
                self._tag_offsets("keyword", text, match.start(), match.end())
        for match in re.finditer(r"\b\d+(?:\.\d+)?\b", text):
            self._tag_offsets("number", text, match.start(), match.end())

    def _configure_tree_tags(self):
        """Refresh standard Treeview row colours after a theme change."""
        if self.file_tree is None:
            return
        field = self.colors.get("field", "#ffffff")
        bg = self.colors.get("bg", "#f0f4f8")
        try:
            self.file_tree.tag_configure("evenrow", background=field)
            self.file_tree.tag_configure("oddrow", background=bg)
        except tk.TclError:
            pass

    def clear_search(self):
        self.search_var.set("")
        self.refresh()

    def reset_filters(self):
        self.extension_var.set("All files")
        self.time_period_var.set("All dates")
        self.name_prefix_var.set("")
        self.search_var.set("")
        self.refresh()

    def choose_directory(self):
        current = self.directory_var.get().strip()
        if not Path(current).is_dir():
            current = str(self.script_dir)
        chosen = filedialog.askdirectory(title="Choose Folder to Scan", initialdir=current)
        if chosen:
            self.directory_var.set(chosen)
            self.refresh()

    def go_up(self):
        current = Path(self.directory_var.get().strip())
        if not current.is_dir():
            return
        parent = current.parent
        if parent != current:
            self.directory_var.set(str(parent))
            self.refresh()

    def _period_window(self):
        """Return the local-time modification window for the selected mask.

        Calendar masks (Today / Yesterday) use local midnight boundaries.
        Hour/day masks are rolling windows ending at the current local time.
        A None start/end means that side of the range is unbounded.
        """
        period = self.time_period_var.get().strip()
        now = datetime.now()

        if period == "All dates":
            return None, None

        if period == "Today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start + timedelta(days=1)
            return start.timestamp(), end.timestamp()

        if period == "Yesterday":
            end = now.replace(hour=0, minute=0, second=0, microsecond=0)
            start = end - timedelta(days=1)
            return start.timestamp(), end.timestamp()

        hour_windows = {
            "Last 1 hour": 1,
            "Last 2 hours": 2,
            "Last 4 hours": 4,
            "Last 6 hours": 6,
            "Last 8 hours": 8,
            "Last 12 hours": 12,
            "Last 18 hours": 18,
            "Last 24 hours": 24,
            "Last 34 hours": 34,
            "Last 48 hours": 48,
            "Last 72 hours": 72,
        }
        if period in hour_windows:
            return (now - timedelta(hours=hour_windows[period])).timestamp(), now.timestamp()

        day_windows = {
            "Last 3 days": 3,
            "Last 7 days": 7,
            "Last 14 days": 14,
            "Last 30 days": 30,
            "Last 60 days": 60,
            "Last 90 days": 90,
            "Last 180 days": 180,
            "Last 365 days": 365,
        }
        if period in day_windows:
            return (now - timedelta(days=day_windows[period])).timestamp(), now.timestamp()

        return None, None

    @staticmethod
    def _format_size(size):
        size = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size < 1024.0 or unit == "TB":
                return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
            size /= 1024.0

    @staticmethod
    def _strip_empty_lines(text):
        lines = str(text or "").splitlines()
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        return "\n".join(lines)

    def _inspect_python_source(self, path):
        result = {
            "description": "",
            "project": "",
            "self_run": "",
            "class_name": "",
            "named": "",
            "version": "",
        }
        if path.suffix.lower() not in (".py", ".pyw", ".pyx"):
            return result
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return result

        patterns = {
            "named": re.compile(r"self\.Named\s*=\s*['\"]([^'\"]+)['\"]", re.I),
            "project": re.compile(r"self\.Project\s*=\s*['\"]([^'\"]+)['\"]", re.I),
            "version": re.compile(r"(?:self\.)?VERSION\s*=\s*['\"]([^'\"]+)['\"]", re.I),
            "class_name": re.compile(r"^\s*class\s+([A-Za-z_]\w*)", re.M),
        }
        for key, pattern in patterns.items():
            match = pattern.search(content)
            if match:
                result[key] = match.group(1).strip()

        result["self_run"] = "Yes" if re.search(r"if\s+__name__\s*==\s*['\"]__main__['\"]", content) else ""

        descs = []
        for pattern in (
            re.compile(r"self\.Description\s*=\s*(?:\"\"\"|''')([\s\S]*?)(?:\"\"\"|''')", re.I),
            re.compile(r"\bDocument\s*=\s*(?:\"\"\"|''')([\s\S]*?)(?:\"\"\"|''')", re.I),
            re.compile(r"self\.Description\s*=\s*['\"]([^'\"\n]+)['\"]", re.I),
        ):
            match = pattern.search(content)
            if match:
                value = self._strip_empty_lines(match.group(1))
                if value and value not in descs:
                    descs.append(value)
        result["description"] = "\n\n".join(descs)
        return result

    def _iter_candidate_files(self, directory, include_subdirs=None):
        if include_subdirs is None:
            include_subdirs = bool(self.include_subdirs_var.get())
        try:
            root = directory.resolve()
            iterator = directory.rglob("*") if include_subdirs else directory.iterdir()
            for path in iterator:
                try:
                    if path.is_file() and path.resolve().is_relative_to(root):
                        yield path
                except OSError:
                    continue
        except OSError:
            return

    def _matches_extension(self, path, selected=None):
        if selected is None:
            selected = self._normalise_extension(self.extension_var.get())
        if selected == "All files":
            return True
        return path.suffix.lower() == selected.lower()

    def _matches_date(self, modified_ts, period=None):
        if period is None:
            period = self.time_period_var.get().strip()
        if period == "All dates":
            return True

        modified = datetime.fromtimestamp(modified_ts)
        now = datetime.now()

        if period == "Today":
            return modified.date() == now.date()
        if period == "Yesterday":
            return modified.date() == (now - timedelta(days=1)).date()

        hour_windows = {
            "Last 1 hour": 1, "Last 2 hours": 2, "Last 4 hours": 4,
            "Last 6 hours": 6, "Last 8 hours": 8, "Last 12 hours": 12,
            "Last 18 hours": 18, "Last 24 hours": 24, "Last 34 hours": 34,
            "Last 48 hours": 48, "Last 72 hours": 72,
        }
        if period in hour_windows:
            age_seconds = time.time() - modified_ts
            return age_seconds <= hour_windows[period] * 3600

        day_windows = {
            "Last 3 days": 3, "Last 7 days": 7, "Last 14 days": 14,
            "Last 30 days": 30, "Last 60 days": 60, "Last 90 days": 90,
            "Last 180 days": 180, "Last 365 days": 365,
        }
        if period in day_windows:
            age_seconds = time.time() - modified_ts
            return age_seconds <= day_windows[period] * 86400

        return True

    def _scan_settings(self):
        """Read the scan inputs on the main thread; Tk variables are not read from workers."""
        return {
            "directory_text": self.directory_var.get().strip(),
            "include_subdirs": bool(self.include_subdirs_var.get()),
            "extension": self._normalise_extension(self.extension_var.get()),
            "period": self.time_period_var.get().strip(),
            "prefix": self.name_prefix_var.get().strip().lower(),
            "search": self.search_var.get().strip().lower(),
        }

    def _scan(self, settings):
        """Scan using values already read from the UI. Touches no Tk objects."""
        directory_text = os.path.expandvars(os.path.expanduser(settings["directory_text"]))
        if not directory_text:
            raise ValueError("Choose a folder before scanning.")
        directory = Path(directory_text)
        if not directory.is_dir():
            raise FileNotFoundError(f"Folder not found: {directory}")

        prefix = settings["prefix"]
        search_text = settings["search"]
        records = []
        stats = {"candidates": 0, "type": 0, "date": 0, "prefix": 0, "search": 0, "stat": 0}
        excluded = {}

        for path in self._iter_candidate_files(directory, settings["include_subdirs"]):
            stats["candidates"] += 1
            if not self._matches_extension(path, settings["extension"]):
                stats["type"] += 1
                excluded[str(path)] = "Type"
                continue
            if prefix and not path.name.lower().startswith(prefix):
                stats["prefix"] += 1
                excluded[str(path)] = "Prefix"
                continue
            try:
                stat = path.stat()
            except OSError:
                stats["stat"] += 1
                excluded[str(path)] = "File unavailable"
                continue
            if not self._matches_date(stat.st_mtime, settings["period"]):
                stats["date"] += 1
                excluded[str(path)] = "Modified"
                continue

            meta = self._inspect_python_source(path)
            record = {
                **meta,
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                "modified_ts": stat.st_mtime,
                "size": self._format_size(stat.st_size),
                "size_bytes": stat.st_size,
                "filename": path.name,
                "path": str(path),
            }
            if search_text:
                haystack = " ".join(str(record.get(k, "")) for k in (
                    "description", "project", "class_name", "named", "version", "filename", "path"
                )).lower()
                if search_text not in haystack:
                    stats["search"] += 1
                    excluded[str(path)] = "Search"
                    continue
            records.append(record)

        stats["shown"] = len(records)
        return records, stats, excluded

    def scan_files(self):
        """Synchronous scan, kept for existing callers; the UI uses refresh()."""
        records, stats, excluded = self._scan(self._scan_settings())
        self._last_scan_stats = stats
        self._last_scan_excluded = excluded
        return records

    def refresh(self, on_done=None):
        """Scan in a worker thread; the table is filled on the main thread when it finishes."""
        if self.file_tree is None:
            self.status_var.set(f"Cannot scan: file table unavailable. {TREEVIEW_IMPORT_ERROR}")
            return
        settings = self._scan_settings()
        self._scan_token += 1
        token = self._scan_token
        box = {}

        def work():
            try:
                box["result"] = self._scan(settings)
            except Exception as exc:
                box["error"] = exc

        worker = threading.Thread(target=work, name="browse-chris-scan", daemon=True)
        self.status_var.set("Scanning…")
        self._set_title_status("Scanning…")
        worker.start()

        def poll():
            if token != self._scan_token:
                return  # a newer scan has replaced this one
            if worker.is_alive():
                self.master.after(30, poll)
                return
            self._set_title_status("")
            if "error" in box:
                self.status_var.set(str(box["error"]))
                return
            if "result" not in box:
                self.status_var.set("Scan failed")
                return
            records, stats, excluded = box["result"]
            self._apply_scan(records, stats, excluded)
            if on_done is not None:
                on_done()

        self.master.after(30, poll)

    def _apply_scan(self, records, stats, excluded):
        self._last_scan_stats = stats
        self._last_scan_excluded = excluded
        self.file_tree.delete(*self.file_tree.get_children())
        self._records_by_iid.clear()

        sort_column = str(self.config.get("sort_column", "modified") or "modified")
        descending = bool(self.config.get("sort_descending", True))
        records = self._sorted_records(records, sort_column, descending)

        for record in records:
            values = (
                record.get("self_run", ""),
                record.get("class_name", ""),
                record.get("version", ""),
                record.get("modified", ""),
                record.get("size", ""),
                record.get("filename", ""),
                record.get("path", ""),
            )
            iid = insert_row(self.file_tree, values) if insert_row is not None else self.file_tree.insert("", "end", values=values)
            self._records_by_iid[iid] = record

        self._remember_directory(self.directory_var.get().strip())
        self._restore_selection()
        stats = self._last_scan_stats
        hidden = sum(stats.get(k, 0) for k in ("type", "date", "prefix", "search", "stat"))
        status = (
            f"{len(records)} shown from {stats.get('candidates', len(records))} files"
            f" — hidden: type {stats.get('type', 0)}, modified {stats.get('date', 0)}, "
            f"prefix {stats.get('prefix', 0)}, search {stats.get('search', 0)}"
        )
        if hidden == 0:
            status = f"{len(records)} file{'s' if len(records) != 1 else ''} shown — no files hidden by filters"
        self.status_var.set(status)
        self.save_config()

    def _sorted_records(self, records, column, descending):
        def key(record):
            if column == "size":
                return record.get("size_bytes", 0)
            if column == "modified":
                return record.get("modified_ts", 0)
            return str(record.get(column, "")).lower()
        try:
            return sorted(records, key=key, reverse=descending)
        except Exception:
            return records


    def _restore_selection(self):
        wanted = str(self.config.get("last_record_id", "") or "")
        if not wanted:
            return
        for iid, record in self._records_by_iid.items():
            if record.get("path") == wanted:
                self.file_tree.selection_set(iid)
                self.file_tree.focus(iid)
                self.file_tree.see(iid)
                self.on_row_selected()
                return

    def on_row_selected(self, _event=None):
        selection = self.file_tree.selection() if self.file_tree is not None else ()
        if not selection:
            self.current_selected_path = ""
            self.selected_path_var.set("")
            self._set_preview(None)
            self._update_quick_preview(None)
            return
        record = self._records_by_iid.get(selection[0])
        if not record:
            return
        path = record.get("path", "")
        self.current_selected_path = path
        self.selected_path_var.set(path)
        self.config["last_record_id"] = path
        self._remember_file(path)
        self._set_preview(path)
        self._update_quick_preview(path)
        self.status_var.set(f"Selected: {record.get('filename', '')} — modified {record.get('modified', '')}")

    def _selected_path(self):
        path = self.current_selected_path or self.selected_path_var.get().strip()
        return Path(path) if path else None

    def _remember_directory(self, value):
        if not value:
            return
        history = list(self.config.get("dir_history", []))
        history = [item for item in history if item != value]
        history.insert(0, value)
        self.config["dir_history"] = history[:30]
        if hasattr(self, "directory_combo"):
            self.directory_combo["values"] = tuple(self.config["dir_history"])

    def _remember_file(self, value):
        if not value:
            return
        history = list(self.config.get("file_history", []))
        history = [item for item in history if item != value]
        history.insert(0, value)
        self.config["file_history"] = history[:30]

    # ------------------------------------------------------------------
    # File actions
    # ------------------------------------------------------------------
    def open_file_natively(self, path):
        path = Path(path) if path else None
        if path is None or not path.exists():
            self.status_var.set("Selected file does not exist")
            return
        try:
            if platform.system() == "Windows":
                os.startfile(str(path))
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
            self.status_var.set(f"Opened {path.name}")
        except Exception as exc:
            self.status_var.set(f"Open failed: {exc}")

    def open_selected_natively(self):
        self.open_file_natively(self._selected_path())

    def run_selected(self):
        path = self._selected_path()
        if path is None or not path.is_file():
            self.status_var.set("Select a file first")
            return
        ext = path.suffix.lower()
        try:
            if ext in (".py", ".pyw", ".pyx"):
                subprocess.Popen([sys.executable, str(path)], cwd=str(path.parent))
            elif ext == ".exe":
                subprocess.Popen([str(path)], cwd=str(path.parent))
            elif platform.system() == "Windows" and ext in (".bat", ".cmd"):
                subprocess.Popen(str(path), cwd=str(path.parent), shell=True)
            else:
                self.open_file_natively(path)
                return
            self.status_var.set(f"Launched {path.name}")
        except Exception as exc:
            self.status_var.set(f"Launch failed: {exc}")

    def run_path(self):
        """Compatibility alias for the previous Browse Chris implementation."""
        self.run_selected()

    def open_selected_folder(self):
        path = self._selected_path() or self._preview_path
        if path is None:
            self.status_var.set("Select a file first")
            return
        folder = Path(path).parent if Path(path).is_file() else Path(path)
        if not folder.is_dir():
            self.status_var.set("Selected file folder does not exist")
            return
        self.open_file_natively(folder)

    def open_source_dir(self):
        if not self.directory_var.get().strip():
            self.status_var.set("Choose a scan folder first")
            return
        path = Path(self.directory_var.get().strip())
        if not path.is_dir():
            self.status_var.set("Current folder does not exist")
            return
        self.open_file_natively(path)

    def open_backup_dir(self):
        if not self.backup_directory_var.get().strip():
            self.status_var.set("Choose a backup folder in Config first")
            return
        path = Path(self.backup_directory_var.get().strip())
        try:
            path.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            self.status_var.set(f"Could not create backup folder: {exc}")
            return
        self.open_file_natively(path)

    def backup_file(self, source):
        source = Path(source) if source else None
        if source is None or not source.is_file():
            self.status_var.set("Select a valid file to back up")
            return None
        if not self.backup_directory_var.get().strip():
            self.status_var.set("Choose a backup folder in Config first")
            return None
        backup_dir = Path(self.backup_directory_var.get().strip())
        try:
            backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            target = backup_dir / f"{source.stem}.{stamp}{source.suffix}"
            shutil.copy2(source, target)
            self.status_var.set(f"Backup created: {target.name}")
            return target
        except Exception as exc:
            self.status_var.set(f"Backup failed: {exc}")
            return None

    def backup_selected_file(self):
        self.backup_file(self._selected_path())

    # Old name retained for external callers.
    backup_selected_treeview_file = backup_selected_file

    def browse_file_and_backup(self):
        current = self.directory_var.get().strip()
        if not Path(current).is_dir():
            current = str(self.script_dir)
        chosen = filedialog.askopenfilename(title="Select File to Back Up", initialdir=current)
        if chosen:
            self.backup_file(chosen)

    def backup_now(self):
        self.backup_selected_file()

    def download_selected(self):
        source = self._selected_path()
        if source is None or not source.is_file():
            self.status_var.set("Select a valid file first")
            return
        dest_dir = filedialog.askdirectory(title="Copy Selected File To")
        if not dest_dir:
            return
        try:
            target = Path(dest_dir) / source.name
            shutil.copy2(source, target)
            self.status_var.set(f"Copied {source.name} to {dest_dir}")
        except Exception as exc:
            self.status_var.set(f"Copy failed: {exc}")

    def pick_source_file(self):
        chosen = filedialog.askopenfilename(title="Select File")
        if chosen:
            self.directory_var.set(str(Path(chosen).parent))

            def select_chosen():
                for iid, record in self._records_by_iid.items():
                    if record.get("path") == str(Path(chosen)):
                        self.file_tree.selection_set(iid)
                        self.file_tree.see(iid)
                        self.on_row_selected()
                        break

            self.refresh(on_done=select_chosen)

    def use_path(self, path=None):
        target = Path(path or self.directory_var.get().strip())
        if target.is_dir():
            self.directory_var.set(str(target))
            self.refresh()
        elif target.is_file():
            self.directory_var.set(str(target.parent))
            self.refresh()

    def split_file(self, file_path):
        directory, filename = os.path.split(str(file_path))
        _stem, ext = os.path.splitext(filename)
        return directory, filename, ext

    def dual_drop(self, last_dir=None, last_file=None):
        """Backward-compatible history updater."""
        if last_file:
            self._remember_file(str(last_file))
            self.current_selected_path = str(last_file)
            self.selected_path_var.set(str(last_file))
        if last_dir:
            self.directory_var.set(str(last_dir))
            self._remember_directory(str(last_dir))
        elif last_file:
            self.directory_var.set(str(Path(last_file).parent))
            self._remember_directory(str(Path(last_file).parent))
        self.save_config()
        return self.directory_var.get(), self.current_selected_path

    # ------------------------------------------------------------------
    # HTML Tree publisher
    # ------------------------------------------------------------------
    def _build_html_publish_panel(self, panel):
        panel.columnconfigure(0, weight=1)
        ttk.Label(panel, text="Publishes selected Python source files, then indexes existing HTML files.", wraplength=230, justify="left").grid(
            row=0, column=0, sticky="ew", pady=(0, 8)
        )
        ttk.Label(panel, text="Title").grid(row=1, column=0, sticky="w")
        ttk.Entry(panel, textvariable=self.html_publish_title_var).grid(row=2, column=0, sticky="ew", pady=(2, 7))
        ttk.Label(panel, text="Named").grid(row=3, column=0, sticky="w")
        ttk.Entry(panel, textvariable=self.html_publish_named_var).grid(row=4, column=0, sticky="ew", pady=(2, 7))
        ttk.Label(panel, text="Document").grid(row=5, column=0, sticky="w")
        ttk.Entry(panel, textvariable=self.html_publish_document_var).grid(row=6, column=0, sticky="ew", pady=(2, 7))
        ttk.Label(panel, text="Publish folder").grid(row=7, column=0, sticky="w")
        folder_row = ttk.Frame(panel)
        folder_row.grid(row=8, column=0, sticky="ew", pady=(2, 7))
        folder_row.columnconfigure(0, weight=1)
        ttk.Entry(folder_row, textvariable=self.html_publish_directory_var).grid(row=0, column=0, sticky="ew")
        ttk.Button(folder_row, text="…", width=3, command=self.choose_html_publish_directory).grid(row=0, column=1, padx=(4, 0))
        ttk.Checkbutton(
            panel, text="Selected rows only (otherwise all visible Python files)", variable=self.html_publish_selected_only_var
        ).grid(row=9, column=0, sticky="w", pady=(0, 8))
        ttk.Button(panel, text="Publish Python Files", command=self.publish_html_tree_page).grid(row=10, column=0, sticky="ew", pady=2)
        ttk.Button(panel, text="Publish Files + Update Index", command=self.publish_html_tree_index).grid(row=11, column=0, sticky="ew", pady=2)
        ttk.Button(panel, text="Rebuild + Open Index", command=self.open_html_tree_index).grid(row=12, column=0, sticky="ew", pady=2)
        ttk.Button(panel, text="Open Publish Folder", command=self.open_html_publish_directory).grid(row=13, column=0, sticky="ew", pady=2)
        ttk.Separator(panel).grid(row=14, column=0, sticky="ew", pady=8)
        ttk.Label(panel, textvariable=self.html_publish_status_var, wraplength=230, justify="left").grid(
            row=15, column=0, sticky="ew"
        )

    def _build_quick_preview(self, parent):
        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(0, weight=1)
        self.quick_preview_text = tk.Text(parent, wrap="none", height=6, width=40,
                                          font=("Consolas", 9), state="disabled")
        self.quick_preview_text.grid(row=0, column=0, sticky="nsew")
        quick_y = ttk.Scrollbar(parent, orient="vertical", command=self.quick_preview_text.yview)
        quick_y.grid(row=0, column=1, sticky="ns")
        quick_x = ttk.Scrollbar(parent, orient="horizontal", command=self.quick_preview_text.xview)
        quick_x.grid(row=1, column=0, sticky="ew")
        self.quick_preview_text.configure(yscrollcommand=quick_y.set, xscrollcommand=quick_x.set)
        self._update_quick_preview(None)

    def _update_quick_preview(self, path):
        if self.quick_preview_text is None:
            return
        widget = self.quick_preview_text
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        if path and Path(path).suffix.lower() in (".py", ".pyw", ".pyx"):
            try:
                with Path(path).open("rb") as source:
                    raw = source.read(self.PREVIEW_MAX_BYTES + 1)
                content, _encoding = self._decode_preview(raw[:self.PREVIEW_MAX_BYTES])
                if len(raw) > self.PREVIEW_MAX_BYTES:
                    content += "\n\n--- preview truncated ---\n"
                widget.insert("1.0", content)
            except OSError as exc:
                widget.insert("1.0", f"Cannot preview file: {exc}")
        else:
            widget.insert("1.0", "Select a Python file to preview its source.")
        widget.configure(state="disabled")
        widget.yview_moveto(0)
        widget.xview_moveto(0)

    def choose_html_publish_directory(self):
        current = self.html_publish_directory_var.get().strip() or str(self.script_dir / "tree_reports")
        if not Path(current).is_dir():
            current = str(self.script_dir)
        chosen = filedialog.askdirectory(title="Choose HTML Tree Publish Folder", initialdir=current)
        if chosen:
            self.html_publish_directory_var.set(chosen)
            self.save_config()
            self.refresh_published_files()

    def _html_publisher(self):
        if HtmlTree is None:
            raise RuntimeError("The shared HTML publisher is unavailable.")
        directory = Path(self.html_publish_directory_var.get().strip() or self.script_dir / "tree_reports")
        directory.mkdir(parents=True, exist_ok=True)
        if self.html_tree is None:
            self.html_tree = HtmlTree(
                reports_dir=directory,
                app_name=APP_TITLE,
                default_font_size=14,
                color={
                    "even": self.colors.get("field", "#ffffff"),
                    "odd": self.colors.get("bg", "#f0f4f8"),
                    "header": self.colors.get("selected", "#d0d0d0"),
                    "text": self.colors.get("fg", "#000000"),
                },
            )
        else:
            self.html_tree.set_reports_dir(directory)
        return self.html_tree, directory

    def _publish_html_tree(self, update_index=False, open_index=False):
        if self.file_tree is None or publish_treeview_htmltree is None:
            self.html_publish_status_var.set("Treeview publisher unavailable")
            return None
        try:
            publisher, directory = self._html_publisher()
            result = publish_treeview_htmltree(
                self.file_tree,
                publisher=publisher,
                directory=directory,
                title=self.html_publish_title_var.get().strip() or "Browse Chris Files",
                named=self.html_publish_named_var.get().strip() or "Browse Chris",
                version=VERSION,
                message=self.directory_var.get().strip(),
                document=self.html_publish_document_var.get().strip(),
                selected_only=bool(self.html_publish_selected_only_var.get()),
                remake_the_index=bool(update_index),
                open_index=bool(open_index),
                save_data=True,
                new_filename=False,
            )
            self.html_publish_status_var.set(f"Published to {directory}")
            self.status_var.set(f"HTML Tree published: {directory}")
            self.save_config()
            self.refresh_published_files()
            return result
        except Exception as exc:
            self.html_publish_status_var.set(f"Publish failed: {exc}")
            self.status_var.set(f"HTML Tree publish failed: {exc}")
            return None

    # Source publication is separate from the legacy Treeview report publisher.
    # It uses actual Browse records, preserving multiple selection and sorted order.
    @staticmethod
    def _source_publish_css():
        return """
:root {color-scheme:light;--bg:#f6f8fb;--fg:#1b2638;--panel:#fff;--edge:#d7dfeb;--link:#145b9e;--key:#194faa;--comment:#397c3c;--string:#975000;--number:#8c34a7}
html[data-theme=dark] {color-scheme:dark;--bg:#101821;--fg:#e5eaf2;--panel:#192632;--edge:#41505e;--link:#90c9ff;--key:#8dbbff;--comment:#8bc994;--string:#f4be80;--number:#d5a1ff}
* {box-sizing:border-box} body {margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,sans-serif}
header,main,footer {max-width:1200px;margin:auto;padding:1rem} header {position:sticky;top:0;background:var(--panel);border-bottom:1px solid var(--edge);z-index:2}
a {color:var(--link)} button {padding:.3rem .8rem;margin-right:.4rem;background:var(--panel);color:var(--fg);border:1px solid var(--edge);cursor:pointer}
pre {background:var(--panel);padding:1rem;overflow:auto;border:1px solid var(--edge);border-radius:.5rem;tab-size:4}
code {font:14px/1.55 Consolas,monospace} .line {display:block;white-space:pre;scroll-margin-top:7rem;min-height:1.55em}
.line:target {outline:2px solid var(--link)} .num {display:inline-block;width:4.5em;padding-right:.75em;margin-right:1em;text-align:right;opacity:.6;border-right:1px solid var(--edge);user-select:none}
.kw {color:var(--key);font-weight:bold}.comment {color:var(--comment)}.string {color:var(--string)}.number {color:var(--number)}
.index {background:var(--panel);padding:1rem;border:1px solid var(--edge);border-radius:.5rem;max-height:45vh;overflow:auto}
.index li {overflow-wrap:anywhere;margin:.2rem 0} .files {list-style:none;padding:0} .files li {border-bottom:1px solid var(--edge);padding:.6rem}
#nav,#bottom-nav {display:none} @media(max-width:600px){header,main,footer{padding:.6rem}code{font-size:12px}.num{width:3em;margin-right:.4em}}
"""

    def _source_publish_wrap(self, title, content):
        safe_title = html.escape(str(title))
        return ("<!doctype html>\n<html lang=\"en\" data-theme=\"light\"><head><meta charset=\"utf-8\">"
                "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"><title>" + safe_title
                + "</title><style>" + self._source_publish_css() + "</style></head><body>"
                "<div id=\"nav\"></div><header><strong>" + safe_title + "</strong> "
                "<button type=\"button\" onclick=\"document.documentElement.dataset.theme='light'\">Light</button>"
                "<button type=\"button\" onclick=\"document.documentElement.dataset.theme='dark'\">Dark</button>"
                " <a href=\"index.html\">Published index</a></header><main>" + content + "</main>"
                "<div id=\"bottom-nav\"></div><footer>Browse Chris</footer></body></html>\n")

    @staticmethod
    def _source_publish_definitions(source):
        try:
            tree = ast.parse(source)
        except SyntaxError:
            return []
        found = []
        def walk(node, depth=0):
            for child in ast.iter_child_nodes(node):
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    found.append((child.lineno, depth, child.name))
                    walk(child, depth + 1)
                else:
                    walk(child, depth)
        walk(tree)
        return sorted(found)

    @staticmethod
    def _source_publish_highlight(source):
        lines = source.splitlines(keepends=True)
        if not lines:
            lines = ['']
        offsets = [0]
        for line in lines:
            offsets.append(offsets[-1] + len(line))
        spans = []
        try:
            for token in tokenize.generate_tokens(io.StringIO(source).readline):
                if not (1 <= token.start[0] <= len(lines) and 1 <= token.end[0] <= len(lines)):
                    continue
                kind = None
                if token.type == tokenize.COMMENT: kind = 'comment'
                elif token.type == tokenize.STRING: kind = 'string'
                elif token.type == tokenize.NUMBER: kind = 'number'
                elif token.type == tokenize.NAME and keyword.iskeyword(token.string): kind = 'kw'
                if kind:
                    spans.append((offsets[token.start[0]-1]+token.start[1], offsets[token.end[0]-1]+token.end[1], kind))
        except (tokenize.TokenError, IndentationError, SyntaxError):
            pass
        rendered = []
        for i, line in enumerate(lines):
            lo = offsets[i]
            hi = lo + len(line.rstrip('\r\n'))
            cursor = lo
            parts = []
            for start,end,kind in spans:
                if end <= lo or start >= hi:
                    continue
                start,end = max(start,lo,cursor),min(end,hi)
                if start >= end:
                    continue
                parts.append(html.escape(source[cursor:start]))
                parts.append('<span class="'+kind+'">'+html.escape(source[start:end])+'</span>')
                cursor = end
            parts.append(html.escape(source[cursor:hi]))
            rendered.append('<span class="line" id="line-'+str(i+1)+'"><span class="num">'+str(i+1)+'</span>'+''.join(parts)+'</span>')
        return '\n'.join(rendered)

    def _source_publish_paths(self):
        if self.file_tree is None:
            return []
        if self.html_publish_selected_only_var.get():
            selected = set(self.file_tree.selection())
            items = [iid for iid in self.file_tree.get_children('') if iid in selected]
        else:
            items = self.file_tree.get_children('')
        paths = []
        for iid in items:
            record = self._records_by_iid.get(iid)
            if record:
                path = Path(record.get('path', ''))
                if path.is_file() and path.suffix.lower() in ('.py','.pyw','.pyx'):
                    paths.append(path)
        return paths

    def _source_publish_files(self):
        directory = Path(self.html_publish_directory_var.get().strip() or self.script_dir / 'tree_reports')
        directory.mkdir(parents=True, exist_ok=True)
        paths = self._source_publish_paths()
        if not paths:
            raise ValueError('No Python files selected or visible in Browse. Select files in Browse or disable Selected rows only')
        published = []
        errors = []
        for path in paths:
            try:
                with tokenize.open(str(path)) as stream:
                    source = stream.read()
                # A stable source-path suffix avoids collisions for equal basenames.
                digest = hashlib.sha256(str(path.resolve()).encode('utf-8')).hexdigest()[:10]
                output = directory / (path.stem + '_' + digest + '.html')
                definitions = self._source_publish_definitions(source)
                index = '<nav class="index"><h2>Definitions</h2><ul>'
                for line,depth,name in definitions:
                    index += '<li style="margin-left:'+str(min(depth,12))+'em"><a href="#line-'+str(line)+'">'+html.escape(name)+' — line '+str(line)+'</a></li>'
                index += '</ul></nav>'
                body = '<p>Source: '+html.escape(str(path))+'</p>'+index+'<pre><code>'+self._source_publish_highlight(source)+'</code></pre>'
                output.write_text(self._source_publish_wrap(path.name, body),encoding='utf-8')
                published.append(output)
            except (OSError, UnicodeError, SyntaxError) as exc:
                errors.append(f'{path.name}: {exc}')
        return directory, published, errors

    def _source_rebuild_index(self, directory):
        # Preserve and index every prior HTML document, not just this batch.
        files = sorted((p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in ('.html','.htm') and p.name.lower() not in ('index.html','index.htm')),key=lambda p:p.name.casefold())
        rows = '<h2>Published files ('+str(len(files))+')</h2><ul class="files">'
        from urllib.parse import quote
        for path in files:
            rows += '<li><a href="'+quote(path.name)+'">'+html.escape(path.name)+'</a></li>'
        rows += '</ul>'
        index_path = directory / 'index.html'
        index_path.write_text(self._source_publish_wrap(self.html_publish_title_var.get().strip() or 'Browse Chris Published Files',rows),encoding='utf-8')
        return index_path, len(files)

    def _publish_selected_sources(self, update_index=False):
        try:
            directory, published, errors = self._source_publish_files()
            count = None
            if update_index:
                _, count = self._source_rebuild_index(directory)
            message = f'Published {len(published)} Python file(s)'
            if count is not None:
                message += f'; index contains {count} HTML file(s)'
            if errors:
                message += '; failed: ' + '; '.join(errors[:3])
            self.save_config()
            self.refresh_published_files()
            self.html_publish_status_var.set(message)
            self.status_var.set(message)
            return published
        except Exception as exc:
            self.html_publish_status_var.set(f'Publish failed: {exc}')
            self.status_var.set(f'Publish failed: {exc}')
            return None

    def publish_html_tree_page(self):
        return self._publish_selected_sources(update_index=False)

    def publish_html_tree_index(self):
        return self._publish_selected_sources(update_index=True)

    def open_html_tree_index(self):
        directory = Path(self.html_publish_directory_var.get().strip() or self.script_dir / 'tree_reports')
        try:
            directory.mkdir(parents=True, exist_ok=True)
            index_path, count = self._source_rebuild_index(directory)
            self.open_file_natively(index_path)
            self.refresh_published_files()
            self.html_publish_status_var.set(f'Index updated with {count} HTML file(s)')
        except Exception as exc:
            self.html_publish_status_var.set(f'Open index failed: {exc}')

    def open_html_publish_directory(self):
        target = Path(self.html_publish_directory_var.get().strip() or self.script_dir / "tree_reports")
        target.mkdir(parents=True, exist_ok=True)
        self.open_path_in_explorer(target)

    # ------------------------------------------------------------------
    # HTML Publish tab
    # ------------------------------------------------------------------
    def _build_html_tab(self):
        tab = self.html_tab
        tab.columnconfigure(0, weight=1)
        tab.rowconfigure(1, weight=1)

        heads = ttk.Frame(tab, padding=(10, 10, 10, 4))
        heads.grid(row=0, column=0, sticky="ew")
        heads.columnconfigure(1, weight=1)
        ttk.Label(heads, text="Selected folder", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", padx=(0, 12))
        ttk.Label(heads, textvariable=self.directory_var).grid(row=0, column=1, sticky="w")
        ttk.Label(heads, text="Selected file", font=("Segoe UI", 11, "bold")).grid(row=1, column=0, sticky="w", padx=(0, 12), pady=(2, 0))
        ttk.Label(heads, textvariable=self.selected_path_var).grid(row=1, column=1, sticky="w", pady=(2, 0))

        area = ttk.Panedwindow(tab, orient="horizontal")
        area.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        panel = ttk.LabelFrame(area, text="Publish", padding=9)
        listing = ttk.LabelFrame(area, text="Files in the publish folder", padding=6)
        area.add(panel, weight=1)
        area.add(listing, weight=4)

        # The publish controls scroll independently of the file list.
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(0, weight=1)
        canvas = tk.Canvas(panel, highlightthickness=0, borderwidth=0, width=260)
        scroll = ttk.Scrollbar(panel, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        content = ttk.Frame(canvas)
        window = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
        self._build_html_publish_panel(content)

        listing.columnconfigure(0, weight=1)
        listing.rowconfigure(1, weight=1)
        bar = ttk.Frame(listing)
        bar.grid(row=0, column=0, sticky="ew", pady=(0, 6))
        ttk.Button(bar, text="Open", command=self.launch_published_file).pack(side="left")
        ttk.Button(bar, text="Refresh List", command=self.refresh_published_files).pack(side="left", padx=(6, 0))
        ttk.Label(bar, text="Double-click a file to open it.").pack(side="left", padx=(12, 0))
        tree_frame = ttk.Frame(listing)
        tree_frame.grid(row=1, column=0, sticky="nsew")
        if build_treeview is None:
            ttk.Label(tree_frame, text=f"File table unavailable: {TREEVIEW_IMPORT_ERROR}", padding=12).pack(anchor="w")
            self.published_tree = None
        else:
            self.published_tree = build_treeview(
                tree_frame,
                self.TV_PUBLISHED,
                owner=self,
                caller="Browse Chris Published Files",
                on_double=lambda _event: self.launch_published_file(),
                tooltip=True,
                hscroll=True,
                pack=True,
            )

    def refresh_published_files(self):
        """List the files in the HTML publish folder (this folder only)."""
        if self.published_tree is None:
            return
        self.published_tree.delete(*self.published_tree.get_children())
        self._published_by_iid.clear()
        directory = Path(self.html_publish_directory_var.get().strip() or self.script_dir / "tree_reports")
        if not directory.is_dir():
            self.html_publish_status_var.set(f"Publish folder not found: {directory}")
            return
        rows = []
        try:
            for path in directory.iterdir():
                try:
                    if not path.is_file():
                        continue
                    stat = path.stat()
                except OSError:
                    continue
                rows.append((stat.st_mtime, path, stat.st_size))
        except OSError as exc:
            self.html_publish_status_var.set(f"Cannot list publish folder: {exc}")
            return
        rows.sort(key=lambda item: item[0], reverse=True)
        for modified_ts, path, size in rows:
            values = (
                path.name,
                path.suffix.lower().lstrip("."),
                datetime.fromtimestamp(modified_ts).strftime("%Y-%m-%d %H:%M:%S"),
                self._format_size(size),
                str(path),
            )
            iid = insert_row(self.published_tree, values) if insert_row is not None else self.published_tree.insert("", "end", values=values)
            self._published_by_iid[iid] = path
        self.html_publish_status_var.set(f"{len(rows)} file{'s' if len(rows) != 1 else ''} in {directory}")

    def launch_published_file(self):
        if self.published_tree is None:
            return
        selection = self.published_tree.selection()
        path = self._published_by_iid.get(selection[0]) if selection else None
        if path is None:
            self.html_publish_status_var.set("Select a published file first")
            return
        self.open_file_natively(path)
        self.html_publish_status_var.set(self.status_var.get())

    # ------------------------------------------------------------------
    # Config tab / non-standard actions
    # ------------------------------------------------------------------
    def _build_config_tab(self):
        outer = self.config_tab
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(1, weight=1)
        save_bar = ttk.Frame(outer, padding=10)
        save_bar.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.config_save_button = ttk.Button(save_bar, text="Save Config", command=self.save_config_from_button)
        self.config_save_button.pack(side="left")
        ttk.Label(save_bar, textvariable=self.config_save_status_var).pack(side="left", padx=12)
        canvas = tk.Canvas(outer, highlightthickness=0, background=self.colors["bg"])
        scroll = ttk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        horizontal = ttk.Scrollbar(outer, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=scroll.set, xscrollcommand=horizontal.set)
        canvas.grid(row=1, column=0, sticky="nsew")
        scroll.grid(row=1, column=1, sticky="ns")
        horizontal.grid(row=2, column=0, sticky="ew")
        tab = ttk.Frame(canvas)
        window = canvas.create_window((0, 0), window=tab, anchor="nw")
        self.config_canvas = canvas

        def fit(event=None):
            canvas.itemconfigure(window, width=max(canvas.winfo_width(), tab.winfo_reqwidth()))
            canvas.configure(scrollregion=canvas.bbox("all"))

        tab.bind("<Configure>", fit)
        canvas.bind("<Configure>", fit)
        tab.columnconfigure(0, weight=1)

        dirs = ttk.LabelFrame(tab, text="Folders", padding=10)
        dirs.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        dirs.columnconfigure(1, weight=1)
        ttk.Label(dirs, text="Default scan folder:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Entry(dirs, textvariable=self.directory_var).grid(row=0, column=1, sticky="ew", pady=3)
        ttk.Button(dirs, text="Choose…", command=self.choose_directory).grid(row=0, column=2, padx=(8, 0), pady=3)
        ttk.Label(dirs, text="Backup folder:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Entry(dirs, textvariable=self.backup_directory_var).grid(row=1, column=1, sticky="ew", pady=3)
        ttk.Button(dirs, text="Choose…", command=self.choose_backup_directory).grid(row=1, column=2, padx=(8, 0), pady=3)
        ttk.Label(dirs, text="HTML Tree publish folder:").grid(row=2, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Entry(dirs, textvariable=self.html_publish_directory_var).grid(row=2, column=1, sticky="ew", pady=3)
        ttk.Button(dirs, text="Choose…", command=self.choose_html_publish_directory).grid(row=2, column=2, padx=(8, 0), pady=3)

        scan = ttk.LabelFrame(tab, text="Scan Defaults", padding=10)
        scan.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        ttk.Label(scan, text="File type:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Combobox(scan, textvariable=self.extension_var, values=self.EXTENSION_CHOICES, state="readonly", width=16).grid(row=0, column=1, sticky="w", pady=3)
        ttk.Label(scan, text="Modified:").grid(row=0, column=2, sticky="w", padx=(18, 8), pady=3)
        ttk.Combobox(scan, textvariable=self.time_period_var, values=self.TIME_CHOICES, state="readonly", width=20).grid(row=0, column=3, sticky="w", pady=3)
        ttk.Checkbutton(scan, text="Include subfolders", variable=self.include_subdirs_var).grid(row=1, column=0, columnspan=2, sticky="w", pady=3)
        ttk.Label(scan, text="Filename prefix:").grid(row=1, column=2, sticky="w", padx=(18, 8), pady=3)
        ttk.Entry(scan, textvariable=self.name_prefix_var, width=22).grid(row=1, column=3, sticky="w", pady=3)

        actions = ttk.LabelFrame(tab, text="Browse Chris Actions", padding=10)
        actions.grid(row=2, column=0, sticky="ew", padx=12, pady=6)
        ttk.Button(actions, text="Scan Folder", command=self.refresh).grid(row=0, column=0, padx=(0, 6), pady=3)
        ttk.Button(actions, text="Open Scan Folder", command=self.open_source_dir).grid(row=0, column=2, padx=6, pady=3)
        ttk.Button(actions, text="Open Backup Folder", command=self.open_backup_dir).grid(row=0, column=3, padx=6, pady=3)
        ttk.Button(actions, text="Browse File + Backup", command=self.browse_file_and_backup).grid(row=1, column=0, padx=(0, 6), pady=3, sticky="w")
        ttk.Button(actions, text="Quick HTML Export", command=self.export_html).grid(row=1, column=1, columnspan=2, padx=6, pady=3, sticky="w")

        ttk.Label(
            tab,
            text=(
                "Config contains Browse Chris-specific behaviour and file actions. "
                "Shared appearance, density and window-state controls are kept in UI Choices, matching Image Sidekick."
            ),
            wraplength=900,
            justify="left",
        ).grid(row=3, column=0, sticky="w", padx=14, pady=(4, 12))

        def wheel(event):
            canvas.yview_scroll(-int(event.delta / 120), "units")
            return "break"

        def bind_wheel(widget):
            widget.bind("<MouseWheel>", wheel, add="+")
            for child in widget.winfo_children():
                bind_wheel(child)

        bind_wheel(tab)
        canvas.bind("<MouseWheel>", wheel)

    def choose_backup_directory(self):
        current = self.backup_directory_var.get().strip()
        if not Path(current).is_dir():
            current = str(self.script_dir)
        chosen = filedialog.askdirectory(title="Choose Backup Folder", initialdir=current)
        if chosen:
            self.backup_directory_var.set(chosen)
            self.save_config()

    def export_html(self):
        """Quick standalone HTML export through the common Treeview module."""
        if self.file_tree is None or export_treeview_html is None:
            self.status_var.set("cc_treeviews HTML export is unavailable")
            return None
        try:
            path = export_treeview_html(self.file_tree, parent=self.master.winfo_toplevel())
            if path:
                self.status_var.set(f"Exported HTML: {path}")
            return path
        except Exception as exc:
            self.status_var.set(f"HTML export failed: {exc}")
            return None

    # Old public names retained.
    HTML_create = export_html
    treeview_populate = refresh
    scan_python_files_and_show_tree = scan_files

    # ------------------------------------------------------------------
    # UI Choices - same shared component/fallback pattern as Sidekick
    # ------------------------------------------------------------------
    def _build_ui_choices_tab(self):
        if ui_choices is not None:
            try:
                self.ui_choices_controller = ui_choices.attach(
                    self.ui_choices_tab,
                    window=self.master,
                    config=self.config,
                    save_callback=self.save_config,
                    on_apply=self._apply_ui_theme_choice,
                    embedded=self.embedded,
                    host_context={**self.host_context, "app_file": str(Path(__file__).resolve())},
                    app_name=APP_TITLE,
                    default_window=(1400, 760),
                )
                self.ui_theme_var = self.ui_choices_controller.theme_var
                self.ui_density_var = self.ui_choices_controller.density_var
                self.window_width_var = self.ui_choices_controller.window_width_var
                self.window_height_var = self.ui_choices_controller.window_height_var
                return
            except Exception as exc:
                self.ui_choices_controller = None
                self._ui_choices_error = True
                error = str(exc)
        else:
            error = UI_CHOICES_IMPORT_ERROR or "ui_choices.py not available"
            self._ui_choices_error = True

        # Never silently replace the full UI Choices/Languages panel with a
        # reduced appearance-only panel.  Show the actual failure instead.
        ttk.Label(
            self.ui_choices_tab,
            text=f"Full UI Choices unavailable: {error}\nExpected shared module beside: {Path(__file__).resolve().parent}",
            padding=12,
            wraplength=850,
            justify="left",
        ).pack(anchor="w")
        return

        tab = self.ui_choices_tab
        tab.columnconfigure(0, weight=1)
        appearance = ttk.LabelFrame(tab, text="Appearance", padding=10)
        appearance.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        appearance.columnconfigure(1, weight=1)
        ttk.Label(appearance, text="Theme:").grid(row=0, column=0, sticky="w", padx=(0, 8), pady=3)
        ttk.Combobox(appearance, textvariable=self.ui_theme_var, values=theme_names(), state="readonly", width=26).grid(row=0, column=1, sticky="w", pady=3)
        ttk.Label(appearance, text="Density:").grid(row=1, column=0, sticky="w", padx=(0, 8), pady=3)
        density_frame = ttk.Frame(appearance)
        density_frame.grid(row=1, column=1, sticky="w", pady=3)
        for value in density_names():
            ttk.Radiobutton(density_frame, text=value, value=value, variable=self.ui_density_var).pack(side="left", padx=(0, 10))

        size = ttk.LabelFrame(tab, text="Window Size", padding=10)
        size.grid(row=1, column=0, sticky="ew", padx=12, pady=6)
        ttk.Label(size, text="Width").grid(row=0, column=0, sticky="w")
        ttk.Entry(size, textvariable=self.window_width_var, width=10).grid(row=0, column=1, padx=(6, 16))
        ttk.Label(size, text="Height").grid(row=0, column=2, sticky="w")
        ttk.Entry(size, textvariable=self.window_height_var, width=10).grid(row=0, column=3, padx=(6, 16))
        ttk.Button(size, text="Use Current Size", command=self._capture_current_window_size).grid(row=0, column=4)

        action = ttk.Frame(tab, padding=(12, 6))
        action.grid(row=2, column=0, sticky="ew")
        ttk.Button(action, text="Apply + Save", command=self._apply_ui_theme_choice).pack(side="left")
        ttk.Label(action, textvariable=self.ui_theme_status_var).pack(side="left", padx=12)

        ttk.Label(
            tab,
            text=(
                "Theme, density and window size are saved independently for Browse Chris. "
                "The last tab, scan folder and selected file are restored automatically when possible."
            ),
            wraplength=820,
            justify="left",
        ).grid(row=3, column=0, sticky="nw", padx=14, pady=(4, 12))

    def _capture_current_window_size(self):
        try:
            self.window_width_var.set(str(max(self.master.winfo_width(), 900)))
            self.window_height_var.set(str(max(self.master.winfo_height(), 600)))
        except tk.TclError:
            pass

    def _apply_ui_theme_choice(self, theme=None, density=None, _config=None):
        name = normalize_theme_name(theme if theme is not None else self.ui_theme_var.get())
        density = normalize_density_name(density if density is not None else self.ui_density_var.get())
        try:
            width = int(self.window_width_var.get().strip())
            height = int(self.window_height_var.get().strip())
        except (TypeError, ValueError):
            width, height = 1400, 760
        width = width if 900 <= width <= 7680 else 1400
        height = height if 600 <= height <= 4320 else 760
        self.ui_theme_var.set(name)
        self.ui_density_var.set(density)
        self.window_width_var.set(str(width))
        self.window_height_var.set(str(height))
        self.ui_theme_name = name
        self.ui_density = density
        self.config["ui_theme_name"] = name
        self.config["ui_density"] = density
        self.config["window_width"] = width
        self.config["window_height"] = height

        if self.embedded:
            self.colors = dict(
                self.host_context.get("colors")
                or theme_palette(self.host_context.get("theme_name", name))
            )
        else:
            try:
                self.master.geometry(f"{width}x{height}")
            except (tk.TclError, AttributeError):
                pass
            self.colors = apply_theme(self.master, name, density=density)
        self._configure_tree_tags()
        self._configure_preview_tags()
        self.save_config()
        self.ui_theme_status_var.set(f"Saved: {name} / {density} / {width}×{height}")

    # ------------------------------------------------------------------
    # Small public compatibility helpers retained for existing callers
    # ------------------------------------------------------------------
    def llabel(self, message):
        self.status_var.set(str(message))

    def _log_status(self, message):
        if message and callable(getattr(cpc_treeviews, "Log", None)):
            cpc_treeviews.Log(message)

    def log(self, text):
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {text}", flush=True)
        self._log_status(text)

    def refresh_managed_state(self):
        self.refresh()


def attach(parent, context=None):
    """Attach Browse Chris to an existing Tk container and return its controller."""
    return BrowseChris(parent, embedded=True, host_context=context)


def main():
    root = tk.Tk()
    root.title(APP_TITLE)
    BrowseChris(root)
    root.mainloop()
    # _cc_prepare_window(root, {**globals(), **locals()}).mainloop()


def process():
    """Backward-compatible standalone entry point."""
    main()


if __name__ == "__main__":
    main()