# v2026-11-20_004
"""Reusable Tkinter Notes tab. Markdown-style text notes and a generated tab manifest.

Files beside the calling application:
    <app_name>.tabs.json   current application tab identifiers and labels
    <app_name>.en.txt      editable English notes, created as a blank template
    <app_name>.<lang>.txt  optional translations, for example .fr.txt
    logo.png               optional, shown top left of the Notes header
                           (looked for beside the app, then in the folder above)
    <app_name>_splash.png  optional, shown centered at the end of the notes

The application supplies its live ttk.Notebook and settings dictionary.
The renderer does not depend on tab names to navigate: it selects tab widgets.

Header (fixed, above the scrolling notes; nothing in the .txt files is needed).
Values are read from the calling .py (module-level  named / description / project / version):
    logo.png | named
             | description
             | project  version        (one line, no headings)
    top right: Portfolio link
    bottom row (tight, all four with icon and word):
        Languages, Index, Config, About   (Config / About only when that tab exists)

Index: hidden until the Index button is clicked, again to hide.  Shown at the top of the
notes text: "Index" centered, then for each heading of the Notes text one linked heading
line, and under it the first following line cut to 60 characters plus " ...." (plain text).

Colours: the notes text and the index follow the active ui-choices theme, read from the
live ttk styles, and are re-applied when the theme changes or the Notes tab is shown.
"""
named = "cc_Notes"
version = "13"
project = "Python"
description = "cpc_ system addon to show index and help guild muti-language"

from pathlib import Path
import sys

shared_path = Path(__file__).resolve().parent.parent
if str(shared_path) not in sys.path:
    sys.path.insert(0, str(shared_path))

import json
import re
import webbrowser
import tkinter as tk
from pathlib import Path
from urllib.parse import urlsplit
from tkinter import ttk, font as tkfont

PORTFOLIO_URL = "https://bmulti.github.io/portfolio/"
LINK_COLOR = "#2468bd"      # used only when the theme gives no usable accent colour
INDEX_WIDTH = 60            # index entries: first line cut to this many characters


def _slug(label):
    return re.sub(r"[^a-z0-9]+", "-", label.casefold()).strip("-") or "tab"


def _read_sections(path):
    """Read [intro] and [tab:stable-id] sections; other text is ignored."""
    if not path.is_file():
        return {}
    sections = {}
    key = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        match = re.fullmatch(r"\s*\[(intro|footer|tab:[a-z0-9-]+)\]\s*", line)
        if match:
            key = match.group(1)
            sections.setdefault(key, [])
        elif key is not None:
            sections[key].append(line)
    return {key: "\n".join(lines).strip() for key, lines in sections.items()}


def _source_fields(path):
    """Read the first module-level named / description / project / version from a .py file.

    A line such as  named = "..."  or  named: ...  (also __named__) at the start of a line.
    Quoted and triple-quoted values work.  'name' is used when 'named' is absent.
    Version falls back to a first-line comment such as '# v2026-11-07_006'.
    """
    fields = {}
    try:
        lines = Path(path).read_bytes()[:2_000_000].decode("utf-8-sig", errors="replace").splitlines()
    except OSError:
        return fields
    pattern = re.compile(r"^(?:__)?(named|name|description|project|version)(?:__)?\s*[:=]\s*(.*)$", re.I)
    i = 0
    while i < len(lines):
        match = pattern.match(lines[i])
        i += 1
        if not match:
            continue
        key, value = match.group(1).lower(), match.group(2).strip()
        if key in fields:
            continue
        for quote in ('"""', "'''"):
            if value.startswith(quote):
                body = value[3:]
                if quote in body:
                    value = body.split(quote, 1)[0]
                else:
                    parts = [body]
                    while i < len(lines):
                        if quote in lines[i]:
                            parts.append(lines[i].split(quote, 1)[0])
                            i += 1
                            break
                        parts.append(lines[i])
                        i += 1
                    value = " ".join(parts)
                break
        else:
            quoted = re.match(r"""^[rRuUbB]?(["'])(.*?)\1""", value)
            value = quoted.group(2) if quoted else re.split(r"\s+#", value)[0].rstrip(",;")
        value = " ".join(value.split())
        if value:
            fields[key] = value
    if "named" not in fields and "name" in fields:
        fields["named"] = fields["name"]
    if "version" not in fields and lines:
        match = re.match(r"\s*#\s*(v\S+)", lines[0])
        if match:
            fields["version"] = match.group(1)
    return fields


def _find_language_tab(widget):
    """Find a nested notebook tab whose label contains 'lang'."""
    for child in widget.winfo_children():
        if isinstance(child, ttk.Notebook):
            for tab_id in child.tabs():
                if "lang" in child.tab(tab_id, "text").casefold():
                    return child, tab_id
        found = _find_language_tab(child)
        if found:
            return found
    return None


def _luma(widget, colour):
    try:
        r, g, b = widget.winfo_rgb(colour)
        return (0.299 * r + 0.587 * g + 0.114 * b) / 65535
    except tk.TclError:
        return None


def _ui_colors(widget):
    """(background, foreground, accent, selected_fg) of the active ui-choices theme.

    tk.Text is not themed by ttk, so the colours are read from the live ttk styles
    that the ui-choices theme configures.
    """
    style = ttk.Style(widget)

    def look(name, option, state=None):
        try:
            return str(style.lookup(name, option, state) or "")
        except tk.TclError:
            return ""

    bg = (look("TEntry", "fieldbackground") or look("Treeview", "fieldbackground")
          or look("TFrame", "background") or "#ffffff")
    fg = (look("TEntry", "foreground") or look("TLabel", "foreground")
          or look("TFrame", "foreground") or "#111111")
    accent = (look("Treeview", "background", ["selected"])
              or look("TNotebook.Tab", "background", ["selected"]) or LINK_COLOR)
    sel_fg = (look("Treeview", "foreground", ["selected"])
              or look("TNotebook.Tab", "foreground", ["selected"]) or "#ffffff")
    # A link colour that is too close to the background would vanish: use the text colour.
    lb, la = _luma(widget, bg), _luma(widget, accent)
    if lb is not None and la is not None and abs(lb - la) < 0.25:
        accent = fg
    return bg, fg, accent, sel_fg


def attach(notebook, app_name, settings, directory=None, source=None):
    """Insert a first Notes tab and return its refresh function.

    Call once AFTER creating the other tabs. Example:
      refresh_notes = cc_notes.attach(self.notebook, 'poster_store', self.config,
                                      directory=Path(__file__).parent)
    The notes folder defaults to the calling module's folder (not cc_notes'
    folder), so the same shared code works embedded in other apps.
    After changing settings['language'], call refresh_notes().
    """
    caller = str(source) if source else sys._getframe(1).f_globals.get("__file__")
    if directory is not None:
        folder = Path(directory)
    elif caller:
        folder = Path(caller).resolve().parent
    else:
        folder = Path.cwd()
    folder.mkdir(parents=True, exist_ok=True)
    source_path = Path(caller) if caller and Path(caller).is_file() else folder / f"{app_name}.py"
    fields = _source_fields(source_path)

    tabs = []
    seen = set()
    for tab_id in notebook.tabs():
        label = notebook.tab(tab_id, "text")
        key = _slug(label)
        base, number = key, 2
        while key in seen:
            key = f"{base}-{number}"
            number += 1
        seen.add(key)
        tabs.append((key, label, tab_id))

    # Preserve identifiers across language switching by capturing them now.
    manifest = {"app_name": app_name,
                "tabs": [{"id": key, "label": label} for key, label, _ in tabs]}
    manifest_path = folder / f"{app_name}.tabs.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # Read the generated JSON and associate its stable identifiers with live widgets.
    saved_tabs = json.loads(manifest_path.read_text(encoding="utf-8"))["tabs"]
    tabs = [(item["id"], item["label"], tab_id)
            for item, (_, _, tab_id) in zip(saved_tabs, tabs)]
    english_path = folder / f"{app_name}.en.txt"
    if not english_path.exists():
        template = ["[intro]", "", ""]
        for key, _, _ in tabs:
            template.extend([f"[tab:{key}]", "", ""])
        english_path.write_text("\n".join(template), encoding="utf-8")

    page = ttk.Frame(notebook)
    page.columnconfigure(0, weight=1)
    page.rowconfigure(1, weight=1)
    text = tk.Text(page, wrap="word", padx=16, pady=12, borderwidth=0,
                   highlightthickness=0, cursor="arrow")
    scrollbar = ttk.Scrollbar(page, orient="vertical", command=text.yview)
    text.configure(yscrollcommand=scrollbar.set)
    text.grid(row=1, column=0, sticky="nsew")
    scrollbar.grid(row=1, column=1, sticky="ns")
    base = tkfont.nametofont("TkDefaultFont")
    base_size = abs(int(base.cget("size")))
    title_font = base.copy()
    title_font.configure(size=base_size + 4, weight="bold")
    head_font = base.copy()
    head_font.configure(size=max(base_size + 3, round(base_size * 1.3)), weight="bold", underline=True)
    section_font = base.copy()
    section_font.configure(size=base_size + 2, weight="bold")
    subsection_font = base.copy()
    subsection_font.configure(size=base_size + 1, weight="bold")
    bold_font = base.copy()
    bold_font.configure(weight="bold")
    italic_font = base.copy()
    italic_font.configure(slant="italic")
    link_font = base.copy()
    link_font.configure(underline=True)
    page._notes_fonts = (title_font, head_font, section_font, subsection_font,
                         bold_font, italic_font, link_font)
    # Do not add paragraph spacing: the notes file controls every line break.
    text.tag_configure("title", font=title_font)
    text.tag_configure("link", font=head_font, underline=True)
    text.tag_configure("md_h1", font=section_font)
    text.tag_configure("md_h2", font=subsection_font)
    text.tag_configure("md_bold", font=bold_font)
    text.tag_configure("md_italic", font=italic_font)
    text.tag_configure("web_link", underline=True)
    text.tag_configure("center", justify="center")
    text.tag_configure("idx_title", font=section_font, justify="center")
    text.tag_configure("idx_link", underline=True)

    # ---- optional images (PNG/GIF, no scaling, no Pillow) ----
    images = []
    page._notes_images = images

    def load_image(path):
        if path.is_file():
            try:
                image = tk.PhotoImage(file=str(path))
                images.append(image)
                return image
            except tk.TclError:
                pass
        return None

    logo = load_image(folder / "logo.png") or load_image(folder.parent / "logo.png")
    splash = load_image(folder / f"{app_name}_splash.png")

    def select_tab(tab_id):
        try:
            notebook.select(tab_id)
        except tk.TclError:
            pass

    def find_tab(test):
        return next((tab_id for key, _, tab_id in tabs if test(key)), None)

    ui_tab = find_tab(lambda k: "ui-choice" in k or k == "ui")
    config_tab = find_tab(lambda k: k.startswith("config"))
    about_tab = find_tab(lambda k: "about" in k)

    def open_languages():
        select_tab(ui_tab)
        try:
            found = _find_language_tab(notebook.nametowidget(ui_tab))
            if found:
                found[0].select(found[1])
        except (tk.TclError, KeyError):
            pass

    link_labels = []

    def make_link(parent, caption, command):
        label = ttk.Label(parent, text=caption, font=link_font, cursor="hand2")
        label.bind("<Button-1>", lambda _e: command())
        link_labels.append(label)
        return label

    # ---- fixed header ----
    header = ttk.Frame(page)
    header.grid(row=0, column=0, columnspan=2, sticky="ew", padx=8, pady=(4, 0))
    top = ttk.Frame(header)
    top.pack(fill="x")
    # The right-hand link is packed first, so a wide logo or long text can never push it out.
    right = ttk.Frame(top)
    right.pack(side="right", anchor="n", padx=(8, 0))
    make_link(right, "\U0001F517 Portfolio",
              lambda: webbrowser.open(PORTFOLIO_URL)).pack(anchor="e")
    if logo:
        ttk.Label(top, image=logo).pack(side="left", padx=(0, 8))
    info = ttk.Frame(top)
    info.pack(side="left", fill="x", expand=True)
    if fields.get("named"):
        ttk.Label(info, text=fields["named"], font=bold_font).pack(anchor="w")
    if fields.get("description"):
        ttk.Label(info, text=fields["description"]).pack(anchor="w")
    project_version = "  ".join(v for v in (fields.get("project"), fields.get("version")) if v)
    if project_version:
        ttk.Label(info, text=project_version).pack(anchor="w")

    # The four choices across the bottom of the header, tight: Languages, Index, Config, About.
    bar = ttk.Frame(header)
    bar.pack(fill="x", pady=(3, 0))
    label_buttons = []   # (button, glyph, tab_id): the text follows the live tab label
    index_open = [False]  # the index is hidden until the Index button is clicked

    def add_button(caption, command):
        button = ttk.Button(bar, text=caption, command=command, style="Toolbutton")
        button.pack(side="left", padx=(0, 2))
        return button

    def add_tab_button(glyph, tab_id):
        label_buttons.append((add_button(glyph, lambda: select_tab(tab_id)), glyph, tab_id))

    def toggle_index():
        index_open[0] = not index_open[0]
        refresh()

    if ui_tab:
        add_button("\U0001F310 Languages", open_languages)
    add_button("☰ Index", toggle_index)
    if config_tab:
        add_tab_button("⚙", config_tab)
    if about_tab:
        add_tab_button("ℹ", about_tab)
    ttk.Separator(header, orient="horizontal").pack(fill="x", pady=(4, 0))
    notebook.insert(0, page, text="Notes")

    def apply_colors(_event=None):
        """Notes text and index follow the ui-choices theme."""
        bg, fg, accent, sel_fg = _ui_colors(page)
        try:
            text.configure(background=bg, foreground=fg, insertbackground=fg,
                           selectbackground=accent, selectforeground=sel_fg)
            for tag in ("link", "web_link", "idx_link"):
                text.tag_configure(tag, foreground=accent)
            for label in link_labels:
                label.configure(foreground=accent)
        except tk.TclError:
            pass

    page.bind("<Map>", apply_colors, add="+")
    page.bind("<<ThemeChanged>>", apply_colors, add="+")
    marks = []

    def refresh_header():
        for button, glyph, tab_id in label_buttons:
            try:
                button.configure(text=f"{glyph} {notebook.tab(tab_id, 'text')}")
            except tk.TclError:
                pass

    def refresh():
        language = str(settings.get("language", "en") or "en").lower().strip()
        if not re.fullmatch(r"[a-z]{2,3}(?:-[a-z]{2,3})?", language):
            language = "en"
        en = _read_sections(english_path)
        translated = (_read_sections(folder / f"{app_name}.{language}.txt")
                      if language != "en" else {})
        refresh_header()
        apply_colors()
        text.configure(state="normal")
        text.delete("1.0", "end")
        for old in marks:
            try:
                text.mark_unset(old)
            except tk.TclError:
                pass
        marks.clear()
        entries = []

        def add_entry(label, gravity="left"):
            """Remember a heading's position and text for the index."""
            name = f"notes_h_{len(entries)}"
            text.mark_set(name, "end-1c")
            text.mark_gravity(name, gravity)
            marks.append(name)
            clean = re.sub(r"\[([^\]\n]+)\]\([^)\n]*\)", r"\1", label).replace("*", "")
            entries.append({"text": " ".join(clean.split()), "mark": name, "preview": ""})

        def insert_content(paragraph, heading_link_tag=None):
            """Render simple Markdown without inventing vertical whitespace.

            Supported: # / ## headings, **bold**, *italic*, - list items,
            and [label](https://... or relative/path).
            """
            pattern = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)|\*\*(.+?)\*\*|(?<!\*)\*([^*\n]+)\*(?!\*)")

            def insert_inline(line):
                pos = 0
                for match in pattern.finditer(line):
                    text.insert("end", line[pos:match.start()])
                    if match.group(1) is not None:
                        label, destination = match.group(1), match.group(2).strip()
                        if destination:
                            tag = f"web_link_{text.index('end-1c').replace('.', '_')}_{match.start()}"
                            text.insert("end", label, ("web_link", tag))

                            def open_link(_event, target=destination):
                                parsed = urlsplit(target)
                                if parsed.scheme in ("http", "https"):
                                    webbrowser.open(target)
                                elif not parsed.scheme and not target.startswith(("//", "\\")):
                                    local = Path(target)
                                    if not local.is_absolute():
                                        local = folder / local
                                    webbrowser.open(local.resolve().as_uri())

                            text.tag_bind(tag, "<Button-1>", open_link)
                            text.tag_bind(tag, "<Enter>", lambda _e: text.configure(cursor="hand2"))
                            text.tag_bind(tag, "<Leave>", lambda _e: text.configure(cursor="arrow"))
                        else:
                            text.insert("end", match.group(0))
                    elif match.group(3) is not None:
                        text.insert("end", match.group(3), ("md_bold",))
                    else:
                        text.insert("end", match.group(4), ("md_italic",))
                    pos = match.end()
                text.insert("end", line[pos:])

            for line in paragraph.splitlines(keepends=True):
                ending = "\n" if line.endswith("\n") else ""
                line = line[:-1] if ending else line
                if line.startswith("## "):
                    add_entry(line[3:])
                    if heading_link_tag is not None:
                        text.insert("end", line[3:], ("link", heading_link_tag))
                        heading_link_tag = None
                    else:
                        text.insert("end", line[3:], ("md_h2",))
                elif line.startswith("# "):
                    add_entry(line[2:])
                    if heading_link_tag is not None:
                        text.insert("end", line[2:], ("link", heading_link_tag))
                        heading_link_tag = None
                    else:
                        text.insert("end", line[2:], ("md_h1",))
                else:
                    if line.strip() and entries and not entries[-1]["preview"]:
                        first = re.sub(r"\[([^\]\n]+)\]\([^)\n]*\)", r"\1", line)
                        first = first[2:] if first.startswith("- ") else first
                        entries[-1]["preview"] = " ".join(first.replace("*", "").split())
                    if line.startswith("- "):
                        text.insert("end", "• ")
                        line = line[2:]
                    insert_inline(line)
                if ending:
                    text.insert("end", ending)

        def content(key):
            # A missing or empty translation uses the English text.
            return translated.get(key) or en.get(key) or ""

        intro = content("intro")
        if not any(line.startswith("# ") or line.startswith("## ")
                   for line in intro.splitlines()):
            add_entry("What this application does", gravity="right")
            text.insert("end", "What this application does\n", ("title",))
        if intro:
            insert_content(intro + "\n")
        for index, (key, original_label, tab_id) in enumerate(tabs):
            # Obtain the current visible tab label on every refresh.
            try:
                label = notebook.tab(tab_id, "text")
            except tk.TclError:
                continue
            tag = f"notes_link_{index}"
            text.tag_bind(tag, "<Button-1>", lambda event, target=tab_id: notebook.select(target))
            text.tag_bind(tag, "<Enter>", lambda event: text.configure(cursor="hand2"))
            text.tag_bind(tag, "<Leave>", lambda event: text.configure(cursor="arrow"))
            paragraph = content(f"tab:{key}")
            has_heading = any(line.startswith("# ") or line.startswith("## ")
                              for line in paragraph.splitlines())
            if not has_heading:
                add_entry(label)
                text.insert("end", label + "\n", ("link", tag))
            if paragraph:
                insert_content(paragraph + "\n", heading_link_tag=tag if has_heading else None)
        footer = content("footer")
        if footer:
            insert_content(footer + "\n")
        # Shared support links appear at the bottom of every Notes page.
        insert_content(
            "\n[MrBmulti.com](http://mrbmulti.com)\n"
            "[GitHub link as supplied](https://github/mrBmulti)\n"
            "[But me a coffee: Your support is needed so much. Thank you](https://buymeacoffee.com/bmutli)\n"
        )
        # Centered splash image, if <app_name>_splash.png exists beside the app.
        if splash:
            text.insert("end", "\n")
            start = text.index("end-1c")
            text.image_create("end", image=splash)
            text.insert("end", "\n")
            text.tag_add("center", start, "end-1c")

        # Index (only while the Index button has it open): "Index" centered, then each heading
        # as a link, with the first following line cut to 60 characters plus " ...." under it.
        if index_open[0]:
            text.mark_set("notes_idx_ins", "1.0")
            text.mark_gravity("notes_idx_ins", "right")
            marks.append("notes_idx_ins")
            text.insert("notes_idx_ins", "Index\n", ("idx_title",))
            for number, entry in enumerate(entries):
                tag = f"idx_link_{number}"
                text.insert("notes_idx_ins", entry["text"] + "\n", ("idx_link", tag))
                text.tag_bind(tag, "<Button-1>", lambda _e, mark=entry["mark"]: text.yview(mark))
                text.tag_bind(tag, "<Enter>", lambda _e: text.configure(cursor="hand2"))
                text.tag_bind(tag, "<Leave>", lambda _e: text.configure(cursor="arrow"))
                if entry["preview"]:
                    text.insert("notes_idx_ins", entry["preview"][:INDEX_WIDTH].rstrip() + " ....\n")
            text.insert("notes_idx_ins", "\n")
        text.configure(state="disabled")
        if index_open[0]:
            text.yview_moveto(0)

    # Shared UI Choices can locate the callback even if attached before Notes.
    notebook._cpc_notes_refresh = refresh
    refresh()
    return refresh


# Presentation-only teaching interface; imported helper functions remain unchanged.
if __name__ == "__main__":
    import sys as _guide_sys
    from cpc_helper_guide import launch as _launch_helper_guide
    _launch_helper_guide("notes", _guide_sys.modules["__main__"], __file__)