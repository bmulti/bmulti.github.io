# ui_theme.py
# revised -store - 

named = 'App Themes'
version = "12"
project = "Python"
description = "Shared UI theme catalogue and help system"

from pathlib import Path
import base64
import builtins
import colorsys
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import time
import tkinter as tk
from tkinter import ttk

try:
    from PIL import Image, ImageTk
except Exception:
    Image = None
    ImageTk = None

# Shared UI theme catalogue.  Keep app-specific business logic out of this file.
APP_SPLASH_HEIGHT = 400
APP_SPLASH_DURATION_MS = 1000
APP_SPLASH_MIN_MS = 2000
APP_SPLASH_TIMEOUT_MS = 6000
# The start-up splash is always the code-generated one.  The splash file stays available
# (app_splash_path) for About, identity and other parts, but is not shown at start.
APP_SPLASH_USE_FILE = False
THEMES = {
    "Graphite": {
        "bg": "#202124", "panel": "#2b2d31", "field": "#303236", "fg": "#f2f2f2",
        "muted": "#b5b7ba", "selected": "#5f6b7a", "selected_hover": "#6e7b8c",
        "selected_fg": "#ffffff", "border": "#45474c", "button_hover": "#3a3d42",
        "button_pressed": "#45484e",
        "evenrow": "#303236", "oddrow": "#3e3f43",
    },
    "Pastel Slate": {
        "bg": "#25282d", "panel": "#343944", "field": "#303641", "fg": "#f6f4f0",
        "muted": "#c0c5ce", "selected": "#72819b", "selected_hover": "#8290a8",
        "selected_fg": "#ffffff", "border": "#596170", "button_hover": "#46505e",
        "button_pressed": "#55606e",
        "evenrow": "#303641", "oddrow": "#3e434d",
    },
    "Pastel Sage": {
        "bg": "#252a27", "panel": "#343d37", "field": "#303833", "fg": "#f4f3ed",
        "muted": "#c2c8bf", "selected": "#78927f", "selected_hover": "#88a08e",
        "selected_fg": "#ffffff", "border": "#57645b", "button_hover": "#455249",
        "button_pressed": "#526158",
        "evenrow": "#303833", "oddrow": "#3e4540",
    },
    "Pastel Plum": {
        "bg": "#29262c", "panel": "#3b3440", "field": "#363039", "fg": "#f7f1f6",
        "muted": "#cbbfca", "selected": "#947a96", "selected_hover": "#a58aa6",
        "selected_fg": "#ffffff", "border": "#625666", "button_hover": "#504454",
        "button_pressed": "#5c4e61",
        "evenrow": "#363039", "oddrow": "#443e46",
    },
    "Pastel Sand": {
        "bg": "#2c2925", "panel": "#403a32", "field": "#39342e", "fg": "#f8f3e9",
        "muted": "#d0c6b7", "selected": "#a58d6f", "selected_hover": "#b39b7b",
        "selected_fg": "#ffffff", "border": "#675d51", "button_hover": "#544b40",
        "button_pressed": "#62574a",
        "evenrow": "#39342e", "oddrow": "#46413b",
    },
    "Pastel Rose": {
        "bg": "#2b2729", "panel": "#403539", "field": "#393035", "fg": "#f9f2f4",
        "muted": "#d0c0c5", "selected": "#a87d89", "selected_hover": "#b78b96",
        "selected_fg": "#ffffff", "border": "#68575d", "button_hover": "#55464b",
        "button_pressed": "#624f55",
        "evenrow": "#393035", "oddrow": "#463e42",
    },
    "Pastel Pink": {
        "bg": "MistyRose", "panel": "LightPink", "field": "#fff8fa", "fg": "#3b2028",
        "muted": "#76505b", "selected": "PaleVioletRed", "selected_hover": "#cf7895",
        "selected_fg": "#ffffff", "border": "#c98da0", "button_hover": "#efbdca",
        "button_pressed": "#dda4b5",
        "evenrow": "#fff8fa", "oddrow": "#ffe9ed",
    },
    "Pastel Orange": {
        "bg": "PeachPuff", "panel": "Bisque", "field": "#fff9f2", "fg": "#402a18",
        "muted": "#765a43", "selected": "DarkOrange", "selected_hover": "#e88728",
        "selected_fg": "#ffffff", "border": "#d7aa7b", "button_hover": "#f2c99d",
        "button_pressed": "#e5b57f",
        "evenrow": "#fff9f2", "oddrow": "#ffecd6",
    },
    "Pastel Yellow": {
        "bg": "LemonChiffon", "panel": "LightGoldenrodYellow", "field": "Ivory", "fg": "#3b3516",
        "muted": "#746b38", "selected": "Goldenrod", "selected_hover": "#c99b2d",
        "selected_fg": "#ffffff", "border": "#d4c76d", "button_hover": "#eee29a",
        "button_pressed": "#dfd17b",
        "evenrow": "#fffff0", "oddrow": "#f3f3e3",
    },
    "Pastel Green": {
        "bg": "Honeydew", "panel": "PaleGreen", "field": "MintCream", "fg": "#17351f",
        "muted": "#4d7258", "selected": "SeaGreen", "selected_hover": "#3c9b69",
        "selected_fg": "#ffffff", "border": "#8bc49b", "button_hover": "#bde7c7",
        "button_pressed": "#a3d8b0",
        "evenrow": "#f5fffa", "oddrow": "#cffdd2",
    },
    "Pastel Blue": {
        "bg": "AliceBlue", "panel": "PowderBlue", "field": "#f8fcff", "fg": "#173247",
        "muted": "#557287", "selected": "SteelBlue", "selected_hover": "#5f96bd",
        "selected_fg": "#ffffff", "border": "#8fb7cf", "button_hover": "#bdd9e8",
        "button_pressed": "#a4cadf",
        "evenrow": "#f8fcff", "oddrow": "#e2f4f8",
    },
    "Pastel Purple": {
        "bg": "Lavender", "panel": "Thistle", "field": "#fcf9ff", "fg": "#34243d",
        "muted": "#705b7a", "selected": "MediumPurple", "selected_hover": "#a184d0",
        "selected_fg": "#ffffff", "border": "#b69ac4", "button_hover": "#d8c5df",
        "button_pressed": "#c8afd2",
        "evenrow": "#fcf9ff", "oddrow": "#f4edf7",
    },
    "Pastel Mint": {
        "bg": "MintCream", "panel": "Aquamarine", "field": "#fbfffd", "fg": "#17382f",
        "muted": "#4e776b", "selected": "SeaGreen", "selected_hover": "#43a17c",
        "selected_fg": "#ffffff", "border": "#8fd0bd", "button_hover": "#b9eadb",
        "button_pressed": "#9fddca",
        "evenrow": "#fbfffd", "oddrow": "#c6ffeb",
    },
    "Pastel Coral": {
        "bg": "#ffe7df", "panel": "LightSalmon", "field": "#fff9f6", "fg": "#47241f",
        "muted": "#7b5750", "selected": "LightCoral", "selected_hover": "#e36f6f",
        "selected_fg": "#ffffff", "border": "#d99a8d", "button_hover": "#f1b5a5",
        "button_pressed": "#e7a08e",
        "evenrow": "#fff9f6", "oddrow": "#ffebe2",
    },
    "Pastel Sea": {
        "bg": "LightCyan", "panel": "PowderBlue", "field": "#f7ffff", "fg": "#17363a",
        "muted": "#52757a", "selected": "CadetBlue", "selected_hover": "#6ba8ad",
        "selected_fg": "#ffffff", "border": "#91c4c9", "button_hover": "#b9e1e4",
        "button_pressed": "#a1d2d6",
        "evenrow": "#f7ffff", "oddrow": "#e2f6f8",
    },
    # Paired light themes.  These deliberately use related but distinct hues
    # for the app background/panels so tables and controls have more visual
    # separation without sacrificing readable dark text.
    "Sky Blue": {
        "bg": "#e8f7ff", "panel": "#cfe9ff", "field": "#fbfdff", "fg": "#173247",
        "muted": "#557287", "selected": "#477a9f", "selected_hover": "#73afd8",
        "selected_fg": "#ffffff", "border": "#98c6df", "button_hover": "#d9effb",
        "button_pressed": "#bedff1",
        "evenrow": "#fbfdff", "oddrow": "#e6f4ff",
    },
    "Blue Sky": {
        "bg": "#eaf2ff", "panel": "#d8f2ff", "field": "#fbfdff", "fg": "#18334a",
        "muted": "#55738a", "selected": "#4779b2", "selected_hover": "#6799d0",
        "selected_fg": "#ffffff", "border": "#9bbddd", "button_hover": "#d6e9f8",
        "button_pressed": "#bed7ed",
        "evenrow": "#fbfdff", "oddrow": "#edf1f4",
    },
    "Sea Aqua": {
        "bg": "#e4f7f7", "panel": "#c9f1eb", "field": "#f9ffff", "fg": "#16383a",
        "muted": "#4f7778", "selected": "#3f7f82", "selected_hover": "#67b1b2",
        "selected_fg": "#ffffff", "border": "#8fc9c8", "button_hover": "#d1ece9",
        "button_pressed": "#b8dfdc",
        "evenrow": "#f9ffff", "oddrow": "#e0f8f5",
    },
    "Turquoise Mint": {
        "bg": "#e2f8f5", "panel": "#c9f5df", "field": "#fbfffd", "fg": "#17382f",
        "muted": "#4e776b", "selected": "#2a8470", "selected_hover": "#4bb89e",
        "selected_fg": "#ffffff", "border": "#8dd1c2", "button_hover": "#ccecdf",
        "button_pressed": "#afe0cf",
        "evenrow": "#fbfffd", "oddrow": "#def9ec",
    },
    "Pink Rose": {
        "bg": "#ffeaf1", "panel": "#f6cad7", "field": "#fffafd", "fg": "#44242e",
        "muted": "#7b5662", "selected": "#b45778", "selected_hover": "#d37494",
        "selected_fg": "#ffffff", "border": "#d9a1b2", "button_hover": "#f2d1db",
        "button_pressed": "#e7b8c7",
        "evenrow": "#fffafd", "oddrow": "#fcecf2",
    },
    "Coral Salmon": {
        "bg": "#ffe8e0", "panel": "#ffc6b8", "field": "#fffaf7", "fg": "#4a2821",
        "muted": "#805b52", "selected": "#b65c51", "selected_hover": "#e58173",
        "selected_fg": "#ffffff", "border": "#dea093", "button_hover": "#f4cabc",
        "button_pressed": "#e9b4a4",
        "evenrow": "#fffaf7", "oddrow": "#ffece6",
    },
    "Rose Pink": {
        "bg": "#fbe8ee", "panel": "#ffd6e3", "field": "#fffafd", "fg": "#43242e",
        "muted": "#7b5662", "selected": "#b25875", "selected_hover": "#cb718d",
        "selected_fg": "#ffffff", "border": "#d5a0b0", "button_hover": "#efd0da",
        "button_pressed": "#e4b8c6",
        "evenrow": "#fffafd", "oddrow": "#ffecf3",
    },
    "Pink Ivory": {
        "bg": "#fff0f4", "panel": "#fff7e7", "field": "#fffdf9", "fg": "#44302e",
        "muted": "#7b6862", "selected": "#a26274", "selected_hover": "#d58c9f",
        "selected_fg": "#ffffff", "border": "#dfb5ad", "button_hover": "#f6dedf",
        "button_pressed": "#ebc9c9",
        "evenrow": "#fffdf9", "oddrow": "#f4f1ed",
    },
    "Mint Green": {
        "bg": "#e8faf3", "panel": "#cef0d7", "field": "#fbfffd", "fg": "#183a2a",
        "muted": "#527762", "selected": "#3f8259", "selected_hover": "#61ae7d",
        "selected_fg": "#ffffff", "border": "#94c8a5", "button_hover": "#d2ecda",
        "button_pressed": "#b9dec6",
        "evenrow": "#fbfffd", "oddrow": "#e5f8ea",
    },
    "Yellow Gold": {
        "bg": "#fff9d9", "panel": "#f5e6a7", "field": "#fffdf1", "fg": "#403713",
        "muted": "#75683a", "selected": "#916f1d", "selected_hover": "#c89d32",
        "selected_fg": "#ffffff", "border": "#d8c36e", "button_hover": "#efe5af",
        "button_pressed": "#e0d08c",
        "evenrow": "#fffdf1", "oddrow": "#faf2ce",
    },
    "Green Mint": {
        "bg": "#edf9e9", "panel": "#d5f3e4", "field": "#fbfffb", "fg": "#1c3a27",
        "muted": "#587563", "selected": "#448358", "selected_hover": "#65aa7a",
        "selected_fg": "#ffffff", "border": "#9ac8a8", "button_hover": "#d8eddc",
        "button_pressed": "#c0dec7",
        "evenrow": "#fbfffb", "oddrow": "#e4f8ed",
    },
    "Ivory Beige": {
        "bg": "#fffdf0", "panel": "#eadfca", "field": "#fffef9", "fg": "#40382c",
        "muted": "#776d5d", "selected": "#8a7352", "selected_hover": "#ad946f",
        "selected_fg": "#ffffff", "border": "#cdbb9b", "button_hover": "#eee4d2",
        "button_pressed": "#ddd0ba",
        "evenrow": "#fffef9", "oddrow": "#f7f3e8",
    },
    "Lavender Plum": {
        "bg": "#f0eaff", "panel": "#dfc9e8", "field": "#fdfaff", "fg": "#39273f",
        "muted": "#725e79", "selected": "#8a629e", "selected_hover": "#a078b2",
        "selected_fg": "#ffffff", "border": "#b8a0c2", "button_hover": "#e2d2e7",
        "button_pressed": "#cfb9d8",
        "evenrow": "#fdfaff", "oddrow": "#f5edf9",
    },
    "Lilac Lavender": {
        "bg": "#f7ecff", "panel": "#e9ddfa", "field": "#fefbff", "fg": "#392b43",
        "muted": "#73617d", "selected": "#8667a3", "selected_hover": "#a788c4",
        "selected_fg": "#ffffff", "border": "#c1acd0", "button_hover": "#e8dcf0",
        "button_pressed": "#d5c4e1",
        "evenrow": "#fefbff", "oddrow": "#f5eefd",
    },
    "Peach Orange": {
        "bg": "#fff0df", "panel": "#ffd0a6", "field": "#fffaf4", "fg": "#452d1b",
        "muted": "#7d624a", "selected": "#af6329", "selected_hover": "#e38b47",
        "selected_fg": "#ffffff", "border": "#dda874", "button_hover": "#f4d1ae",
        "button_pressed": "#e8bc90",
        "evenrow": "#fffaf4", "oddrow": "#ffeddb",
    },
    "Beige Peach": {
        "bg": "#f7eddc", "panel": "#ffd9bb", "field": "#fffaf5", "fg": "#433326",
        "muted": "#796856", "selected": "#9c6b49", "selected_hover": "#c58e67",
        "selected_fg": "#ffffff", "border": "#d2b08e", "button_hover": "#ecd7c2",
        "button_pressed": "#ddc2a7",
        "evenrow": "#fffaf5", "oddrow": "#ffedde",
    },
    "Dark Red": {
        "bg": "#210d0d", "panel": "firebrick4", "field": "#2c1414", "fg": "#fff4f4",
        "muted": "#ddbaba", "selected": "#b84545", "selected_hover": "#cc5656",
        "selected_fg": "#ffffff", "border": "#743838", "button_hover": "#7f2f2f",
        "button_pressed": "#963939",
        "evenrow": "#2c1414", "oddrow": "#521616",
    },
    "Dark Green": {
        "bg": "#071b0d", "panel": "darkgreen", "field": "#0d2814", "fg": "#f2fff4",
        "muted": "#b5d4bc", "selected": "#2f8f4c", "selected_hover": "#3da65b",
        "selected_fg": "#ffffff", "border": "#376b45", "button_hover": "#185d2b",
        "button_pressed": "#207137",
        "evenrow": "#0d2814", "oddrow": "#093b0e",
    },
    "Dark Violet": {
        "bg": "#18091f", "panel": "dark violet", "field": "#24102e", "fg": "#fff4ff",
        "muted": "#d7b9df", "selected": "#9b45b8", "selected_hover": "#ad57c9",
        "selected_fg": "#ffffff", "border": "#69357a", "button_hover": "#67217f",
        "button_pressed": "#7a2995",
        "evenrow": "#24102e", "oddrow": "#440b5e",
    },
    "Dark Orange": {
        "bg": "#1f1207", "panel": "#5c2f00", "field": "#2b190b", "fg": "#fff5e8",
        "muted": "#d9b58e", "selected": "#b85d00", "selected_hover": "#d16c08",
        "selected_fg": "#ffffff", "border": "#784717", "button_hover": "#713b08",
        "button_pressed": "#88480a",
        "evenrow": "#2b190b", "oddrow": "#452505",
    },
    "Dark Gold": {
        "bg": "#1b1707", "panel": "goldenrod4", "field": "#29220b", "fg": "#fff9df",
        "muted": "#d8ca91", "selected": "#9d7b18", "selected_hover": "#b69020",
        "selected_fg": "#ffffff", "border": "#6f5c22", "button_hover": "#665214",
        "button_pressed": "#7a6418",
        "evenrow": "#29220b", "oddrow": "#3e300a",
    },
    "Dark Cyan": {
        "bg": "#061a1b", "panel": "cyan4", "field": "#0b282a", "fg": "#efffff",
        "muted": "#add4d5", "selected": "#248a8d", "selected_hover": "#31a1a4",
        "selected_fg": "#ffffff", "border": "#32696b", "button_hover": "#14595b",
        "button_pressed": "#196d70",
        "evenrow": "#0b282a", "oddrow": "#09393a",
    },
    "Dark Blue": {
        "bg": "#070d20", "panel": "navy", "field": "#0d1730", "fg": "#f2f6ff",
        "muted": "#b3c2df", "selected": "#3459a6", "selected_hover": "#426bc0",
        "selected_fg": "#ffffff", "border": "#354b78", "button_hover": "#172d61",
        "button_pressed": "#203b7a",
        "evenrow": "#0d1730", "oddrow": "#1f2941",
    },
    "Dark Indigo": {
        "bg": "#0b0d1b", "panel": "midnight blue", "field": "#15182b", "fg": "#f5f4ff",
        "muted": "#bdbdd8", "selected": "#4e5598", "selected_hover": "#6068b2",
        "selected_fg": "#ffffff", "border": "#41466d", "button_hover": "#252a55",
        "button_pressed": "#31376b",
        "evenrow": "#15182b", "oddrow": "#272a3c",
    },
    "Dark Magenta": {
        "bg": "#1b0717", "panel": "magenta4", "field": "#2a0d24", "fg": "#fff2fc",
        "muted": "#d9b3cf", "selected": "#9a347f", "selected_hover": "#b34396",
        "selected_fg": "#ffffff", "border": "#6d315d", "button_hover": "#631b51",
        "button_pressed": "#792363",
        "evenrow": "#2a0d24", "oddrow": "#4d0849",
    },
    "Dark Purple": {
        "bg": "#150b1b", "panel": "purple4", "field": "#22122b", "fg": "#fbf3ff",
        "muted": "#ccb9d6", "selected": "#713b91", "selected_hover": "#864ca8",
        "selected_fg": "#ffffff", "border": "#563763", "button_hover": "#472052",
        "button_pressed": "#592867",
        "evenrow": "#22122b", "oddrow": "#3c165b",
    },
    "Dark Brown": {
        "bg": "#18100a", "panel": "saddlebrown", "field": "#271a11", "fg": "#fff6ed",
        "muted": "#d2bba8", "selected": "#8e5835", "selected_hover": "#a66a42",
        "selected_fg": "#ffffff", "border": "#664630", "button_hover": "#57351f",
        "button_pressed": "#6b4227",
        "evenrow": "#271a11", "oddrow": "#432612",
    },
    "Dark Teal": {
        "bg": "#071716", "panel": "#124c49", "field": "#0d2523", "fg": "#effffb",
        "muted": "#acd0ca", "selected": "#2b7e77", "selected_hover": "#37958d",
        "selected_fg": "#ffffff", "border": "#35645f", "button_hover": "#1b5c57",
        "button_pressed": "#22706a",
        "evenrow": "#0d2523", "oddrow": "#0f3634",
    },
    "Dark Charcoal": {
        "bg": "#111315", "panel": "#25292d", "field": "#1b1f22", "fg": "#f4f6f7",
        "muted": "#b7bec3", "selected": "#59636b", "selected_hover": "#6b767f",
        "selected_fg": "#ffffff", "border": "#41484e", "button_hover": "#343a3f",
        "button_pressed": "#41484e",
        "evenrow": "#1b1f22", "oddrow": "#2c3033",
    },
    "High Contrast Black": {
        "bg": "#000000", "panel": "#161616", "field": "#0d0d0d", "fg": "#ffffff",
        "muted": "#d0d0d0", "selected": "#ffd84d", "selected_hover": "#ffe477",
        "selected_fg": "#000000", "border": "#ffffff", "button_hover": "#333333",
        "button_pressed": "#4a4a4a",
        "evenrow": "#0d0d0d", "oddrow": "#232323",
    },
    "High Contrast Navy": {
        "bg": "#07111f", "panel": "#10233c", "field": "#0b1a2d", "fg": "#ffffff",
        "muted": "#d4e0ef", "selected": "#f2c14e", "selected_hover": "#f8d170",
        "selected_fg": "#08111c", "border": "#dce9f7", "button_hover": "#1a3555",
        "button_pressed": "#244466",
        "evenrow": "#0b1a2d", "oddrow": "#1f2c3e",
    },
    "High Contrast Light": {
        "bg": "#f5f3ec", "panel": "#dedbd0", "field": "#ffffff", "fg": "#111111",
        "muted": "#444444", "selected": "#3f5f7f", "selected_hover": "#52779b",
        "selected_fg": "#ffffff", "border": "#252525", "button_hover": "#c8c5bb",
        "button_pressed": "#b8b4aa",
        "evenrow": "#ffffff", "oddrow": "#f5f4f0",
    },
}


# Additional application palettes derived from the colour families in cc_Rainbow.
# Existing theme names remain unchanged; these extend the catalogue only.
THEMES.update({
    "Light Ice": {
        "bg": "#eef9ff", "panel": "#d7effb", "field": "#ffffff", "fg": "#173247",
        "muted": "#557287", "selected": "#3f7898", "selected_hover": "#5b96b8",
        "selected_fg": "#ffffff", "border": "#9bc5d9", "button_hover": "#d9eef7",
        "button_pressed": "#bfddea",
        "evenrow": "#ffffff", "oddrow": "#e9f6fd",
    },
    "Light Mint": {
        "bg": "#edfdf6", "panel": "#d4f3e3", "field": "#ffffff", "fg": "#16382b",
        "muted": "#507565", "selected": "#397d60", "selected_hover": "#56a17f",
        "selected_fg": "#ffffff", "border": "#99ccb4", "button_hover": "#d8f0e3",
        "button_pressed": "#bee2cf",
        "evenrow": "#ffffff", "oddrow": "#e6f8ef",
    },
    "Light Peach": {
        "bg": "#fff3e8", "panel": "#f9ddc4", "field": "#ffffff", "fg": "#432d21",
        "muted": "#7b6254", "selected": "#9b6340", "selected_hover": "#bd8059",
        "selected_fg": "#ffffff", "border": "#dcb99f", "button_hover": "#f4decf",
        "button_pressed": "#e8c9b3",
        "evenrow": "#ffffff", "oddrow": "#fdf2e9",
    },
    "Vivid Red Cyan": {
        "bg": "#fff4f4", "panel": "#ffd9d9", "field": "#ffffff", "fg": "#301414",
        "muted": "#714c4c", "selected": "#b21f2d", "selected_hover": "#cf3340",
        "selected_fg": "#ffffff", "border": "#d79a9f", "button_hover": "#ffd0d4",
        "button_pressed": "#f5b7bd",
        "evenrow": "#ffffff", "oddrow": "#fff1f1",
    },
    "Vivid Blue Gold": {
        "bg": "#eef5ff", "panel": "#d4e3ff", "field": "#ffffff", "fg": "#132b4d",
        "muted": "#506889", "selected": "#1f5fbf", "selected_hover": "#3478d5",
        "selected_fg": "#ffffff", "border": "#8eaddd", "button_hover": "#cbdcff",
        "button_pressed": "#afc9f4",
        "evenrow": "#ffffff", "oddrow": "#eff4ff",
    },
    "Vivid Purple Lime": {
        "bg": "#f8f1ff", "panel": "#ead9ff", "field": "#ffffff", "fg": "#321445",
        "muted": "#715482", "selected": "#7b2fa0", "selected_hover": "#9842bd",
        "selected_fg": "#ffffff", "border": "#baa0cb", "button_hover": "#e5d1ef",
        "button_pressed": "#d3bae0",
        "evenrow": "#ffffff", "oddrow": "#f8f2ff",
    },
    "Cool Ocean": {
        "bg": "#eaf8fa", "panel": "#cdebed", "field": "#fbffff", "fg": "#15383b",
        "muted": "#4e7478", "selected": "#287f86", "selected_hover": "#3d9aa2",
        "selected_fg": "#ffffff", "border": "#8ac3c7", "button_hover": "#cfe9eb",
        "button_pressed": "#b6dade",
        "evenrow": "#fbffff", "oddrow": "#e7f6f7",
    },
    "Cool Steel": {
        "bg": "#edf3f8", "panel": "#d4e0e9", "field": "#ffffff", "fg": "#1b3345",
        "muted": "#5a7182", "selected": "#4a6f8d", "selected_hover": "#6388a5",
        "selected_fg": "#ffffff", "border": "#9db2c3", "button_hover": "#d4e1ea",
        "button_pressed": "#bdcfdb",
        "evenrow": "#ffffff", "oddrow": "#f0f4f8",
    },
    "Cool Lavender": {
        "bg": "#f2efff", "panel": "#dfd8f5", "field": "#fefeff", "fg": "#302847",
        "muted": "#6c6384", "selected": "#64558f", "selected_hover": "#7c6ba9",
        "selected_fg": "#ffffff", "border": "#aca1ca", "button_hover": "#ddd6ef",
        "button_pressed": "#c9c0e2",
        "evenrow": "#fefeff", "oddrow": "#f4f2fc",
    },
    "Warm Sunset": {
        "bg": "#fff1e8", "panel": "#ffd7bf", "field": "#fffdfb", "fg": "#48291d",
        "muted": "#7d5f50", "selected": "#b75c35", "selected_hover": "#d1734d",
        "selected_fg": "#ffffff", "border": "#dda48b", "button_hover": "#f7d0bc",
        "button_pressed": "#eab89f",
        "evenrow": "#fffdfb", "oddrow": "#ffefe5",
    },
    "Warm Terracotta": {
        "bg": "#f9eee9", "panel": "#e8c7b8", "field": "#fffdfc", "fg": "#452c25",
        "muted": "#7b625a", "selected": "#995743", "selected_hover": "#b56d57",
        "selected_fg": "#ffffff", "border": "#c79e8f", "button_hover": "#e7c7bb",
        "button_pressed": "#d7b1a3",
        "evenrow": "#fffdfc", "oddrow": "#faf1ec",
    },
    "Warm Honey": {
        "bg": "#fff8e4", "panel": "#f3e0a9", "field": "#fffdf6", "fg": "#403512",
        "muted": "#74683d", "selected": "#8a6a18", "selected_hover": "#a88428",
        "selected_fg": "#ffffff", "border": "#d0bb74", "button_hover": "#eee0ae",
        "button_pressed": "#ddca8c",
        "evenrow": "#fffdf6", "oddrow": "#faf2d8",
    },
    "Complementary Blue Orange": {
        "bg": "#eef5ff", "panel": "#d4e2f3", "field": "#ffffff", "fg": "#17334c",
        "muted": "#5a7085", "selected": "#b65a18", "selected_hover": "#d16e2b",
        "selected_fg": "#ffffff", "border": "#a7b7c6", "button_hover": "#f4dcc7",
        "button_pressed": "#e5c4a7",
        "evenrow": "#ffffff", "oddrow": "#f0f5fb",
    },
    "Complementary Teal Coral": {
        "bg": "#edf9f7", "panel": "#d0ece7", "field": "#ffffff", "fg": "#173b37",
        "muted": "#567671", "selected": "#ad5149", "selected_hover": "#c9675d",
        "selected_fg": "#ffffff", "border": "#94c7be", "button_hover": "#f1d2ce",
        "button_pressed": "#dfbbb5",
        "evenrow": "#ffffff", "oddrow": "#eaf7f4",
    },
    "Complementary Purple Gold": {
        "bg": "#f5efff", "panel": "#e4d8f3", "field": "#ffffff", "fg": "#39284a",
        "muted": "#71617f", "selected": "#8a6714", "selected_hover": "#a57f24",
        "selected_fg": "#ffffff", "border": "#b7a6c6", "button_hover": "#eee1bd",
        "button_pressed": "#ddcd9e",
        "evenrow": "#ffffff", "oddrow": "#f6f3fb",
    },
    "Tetradic Red Green Violet Gold": {
        "bg": "#f8f2f2", "panel": "#e6d8df", "field": "#ffffff", "fg": "#35242c",
        "muted": "#765f69", "selected": "#6f3f87", "selected_hover": "#88539e",
        "selected_fg": "#ffffff", "border": "#b8a1ac", "button_hover": "#e7d8b6",
        "button_pressed": "#d5c49b",
        "evenrow": "#ffffff", "oddrow": "#f7f3f5",
    },
    "Tetradic Coral Teal Indigo Sand": {
        "bg": "#f5f4ef", "panel": "#e5ddd0", "field": "#ffffff", "fg": "#30313c",
        "muted": "#6c6c76", "selected": "#366f74", "selected_hover": "#4d888d",
        "selected_fg": "#ffffff", "border": "#aaa9a0", "button_hover": "#ead5cb",
        "button_pressed": "#dac2b6",
        "evenrow": "#ffffff", "oddrow": "#f6f3ef",
    },
    "Tetradic Berry Mint Navy Amber": {
        "bg": "#f5f1f6", "panel": "#dfd8e2", "field": "#ffffff", "fg": "#342b39",
        "muted": "#706477", "selected": "#3f5c82", "selected_hover": "#55749a",
        "selected_fg": "#ffffff", "border": "#aaa2af", "button_hover": "#d6eadf",
        "button_pressed": "#bfd8ca",
        "evenrow": "#ffffff", "oddrow": "#f5f3f6",
    },
    "Tyetradic Blue Orange Magenta Green": {
        "bg": "#f2f4fa", "panel": "#dce2ef", "field": "#ffffff", "fg": "#293247",
        "muted": "#667087", "selected": "#295f9a", "selected_hover": "#3d77b4",
        "selected_fg": "#ffffff", "border": "#9ba9c0", "button_hover": "#efd9c7",
        "button_pressed": "#dfc2aa",
        "evenrow": "#ffffff", "oddrow": "#f2f4f9",
    },
    "Tyetradic Pink Lime Cocoa Cyan": {
        "bg": "#f8f2f4", "panel": "#eadce1", "field": "#ffffff", "fg": "#3b2b31",
        "muted": "#75636a", "selected": "#725339", "selected_hover": "#8b6a4d",
        "selected_fg": "#ffffff", "border": "#b2a3a8", "button_hover": "#d8edcf",
        "button_pressed": "#c0dcb4",
        "evenrow": "#ffffff", "oddrow": "#f8f3f4",
    },
    "Tyetradic Tomato Spring Orchid Saddle": {
        "bg": "#f7f2ef", "panel": "#eadbd4", "field": "#ffffff", "fg": "#392c27",
        "muted": "#74665f", "selected": "#7d438b", "selected_hover": "#9658a4",
        "selected_fg": "#ffffff", "border": "#b2a39d", "button_hover": "#d8eadc",
        "button_pressed": "#c0d8c6",
        "evenrow": "#ffffff", "oddrow": "#f8f3f0",
    },
    "Earthy Cornsilk Sienna": {
        "bg": "#fff9e9", "panel": "#efe0c5", "field": "#fffdf7", "fg": "#443327",
        "muted": "#78695d", "selected": "#8f5a3b", "selected_hover": "#a87150",
        "selected_fg": "#ffffff", "border": "#c9b297", "button_hover": "#ead5bd",
        "button_pressed": "#dbc2a7",
        "evenrow": "#fffdf7", "oddrow": "#f9f1e3",
    },
    "Earthy Wheat Teal": {
        "bg": "#f7f0df", "panel": "#e6d8bb", "field": "#fffdf8", "fg": "#3d352b",
        "muted": "#746a5d", "selected": "#3f706e", "selected_hover": "#568886",
        "selected_fg": "#ffffff", "border": "#beb29b", "button_hover": "#d7e4dc",
        "button_pressed": "#c1d2c9",
        "evenrow": "#fffdf8", "oddrow": "#f7f2e5",
    },
    "Earthy Khaki Slate": {
        "bg": "#f1efdf", "panel": "#ded9b8", "field": "#fbfaf3", "fg": "#37372f",
        "muted": "#6b6b60", "selected": "#4e6965", "selected_hover": "#66817d",
        "selected_fg": "#ffffff", "border": "#b1ad91", "button_hover": "#d6d3b9",
        "button_pressed": "#c4c0a1",
        "evenrow": "#fbfaf3", "oddrow": "#f2efe0",
    },
})

# Search/filter tags used by UI Choices.  Filtering is AND-based: "Dark Cool"
# returns only themes carrying both words.  A theme can deliberately belong to
# more than one family.
THEME_FILTER_WORDS = (
    "Light", "Medium", "Dark", "Pastel", "Vivid", "High", "Earthy",
    "Tetradic", "Tyetradic", "Cool", "Warm", "Complementary", "Neutral", "Custom",
)

_DARK_PASTELS = {"Pastel Slate", "Pastel Sage", "Pastel Plum", "Pastel Sand", "Pastel Rose"}
_WARM_WORDS = {
    "red", "orange", "yellow", "gold", "pink", "rose", "coral", "salmon",
    "peach", "sand", "beige", "brown", "terracotta", "honey", "amber",
    "sienna", "wheat", "khaki", "cornsilk", "cocoa", "tomato",
}
_COOL_WORDS = {
    "blue", "cyan", "teal", "sea", "aqua", "turquoise", "mint", "green",
    "indigo", "violet", "purple", "lavender", "lilac", "slate", "steel",
    "ocean", "navy", "orchid",
}

def _theme_tags_for_name(name):
    words = {part.lower() for part in re.split(r"[^A-Za-z]+", str(name)) if part}
    tags = set()

    if name == "Graphite":
        tags.update(("Dark", "Neutral"))
    elif name in _DARK_PASTELS:
        tags.update(("Dark", "Pastel"))
    elif name.startswith("Dark "):
        tags.add("Dark")
    elif name == "High Contrast Light":
        tags.update(("High", "Light"))
    elif name.startswith("High Contrast"):
        tags.update(("High", "Dark"))
    else:
        tags.add("Light")

    for family in ("Pastel", "Vivid", "Earthy", "Tetradic", "Tyetradic", "Complementary"):
        if family.lower() in words or name.startswith(family + " "):
            tags.add(family)

    if words & _WARM_WORDS:
        tags.add("Warm")
    if words & _COOL_WORDS:
        tags.add("Cool")
    if not (tags & {"Warm", "Cool"}) and "Neutral" not in tags:
        tags.add("Neutral")
    return tuple(tag for tag in THEME_FILTER_WORDS if tag in tags)

THEME_TAGS = {name: _theme_tags_for_name(name) for name in THEMES}
THEME_NUMBERS = {name: index for index, name in enumerate(THEMES, start=1)}

def theme_filter_keywords():
    return THEME_FILTER_WORDS

def theme_number(name):
    name = normalize_theme_name(name)
    return THEME_NUMBERS.get(name, 0)

def theme_display_name(name):
    name = normalize_theme_name(name)
    number = THEME_NUMBERS.get(name, 0)
    return f"{number:03d}  {name}" if number else name

def theme_tags(name):
    name = normalize_theme_name(name)
    return THEME_TAGS.get(name, ())

def theme_catalog(filter_text=""):
    names = theme_names(filter_text=filter_text)
    return tuple({
        "number": THEME_NUMBERS[name],
        "name": name,
        "display": theme_display_name(name),
        "tags": THEME_TAGS.get(name, ()),
    } for name in names)


DEFAULT_THEME = "Graphite"

# Backward-compatible aliases used by earlier cc_theme applications.  Old
# config files can keep their saved names while the shared catalogue evolves.
THEME_ALIASES = {
    "Light Blue": "Pastel Blue",
    "Light Green": "Pastel Green",
    "Light Gold": "Yellow Gold",
    "Light Lavender": "Lilac Lavender",
    "Light Rose": "Rose Pink",
    "Dark Slate": "Pastel Slate",
    "Dark Plum": "Pastel Plum",
}


# Shared UI density catalogue. Existing applications that do not pass a density
# continue to use DEFAULT_DENSITY, so this is backward-compatible.
DENSITIES = {
    "Compact": {
        "button_padding": (4, 2),
        "tab_padding": (8, 4),
        "selected_tab_padding": (10, 5),
        "entry_padding": 2,
        "tree_rowheight": 21,
        "tree_heading_padding": (4, 4),
    },
    "Normal": {
        "button_padding": (7, 4),
        "tab_padding": (14, 8),
        "selected_tab_padding": (17, 10),
        "entry_padding": 5,
        "tree_rowheight": 26,
        "tree_heading_padding": (6, 7),
    },
    "Spacious": {
        "button_padding": (11, 7),
        "tab_padding": (18, 10),
        "selected_tab_padding": (22, 12),
        "entry_padding": 7,
        "tree_rowheight": 32,
        "tree_heading_padding": (8, 9),
    },
}

DEFAULT_DENSITY = "Normal"

def density_names():
    return tuple(DENSITIES.keys())

def normalize_density_name(name):
    name = str(name or "").strip().title()
    return name if name in DENSITIES else DEFAULT_DENSITY


def theme_names(filter_text="", numbered=False):
    """Return theme names, optionally narrowed by one or more search/tag words.

    Words are ANDed.  For example, ``Dark Cool`` returns only themes whose
    name/tags match both words.  With no filter this remains backward-compatible
    and returns the plain stable theme names.
    """
    tokens = [token.lower() for token in str(filter_text or "").split() if token.strip()]
    names = []
    for name in THEMES:
        haystack = " ".join((name,) + tuple(THEME_TAGS.get(name, ()))).lower()
        if all(token in haystack for token in tokens):
            names.append(theme_display_name(name) if numbered else name)
    return tuple(names)


def normalize_theme_name(name):
    name = str(name or "").strip()
    # UI Choices may show the stable catalogue number before the theme name.
    name = re.sub(r"^\s*\d{1,4}\s*[-.:)]?\s*", "", name)
    name = THEME_ALIASES.get(name, name)
    return name if name in THEMES else DEFAULT_THEME




def app_icon_path(app_file):
    """Return the same-stem ICO path used by a Tk application."""
    return Path(app_file).resolve().with_suffix(".ico")


def app_splash_path(app_file):
    """Return the splash PNG to use.

    Order: <app>_splash.png, legacy <app>_spash.png, then splash.png / logo.png in
    the application folder.  When none exists the preferred (missing) path is
    returned; the splash is then generated (see show_app_splash).
    """
    source = Path(app_file).resolve()
    preferred = source.with_name(f"{source.stem}_splash.png")
    legacy = source.with_name(f"{source.stem}_spash.png")
    if preferred.is_file():
        return preferred
    if legacy.is_file():
        return legacy
    generic = app_generic_art_path(source)
    if generic is not None:
        return generic
    return preferred


def show_app_splash(root, app_file, duration_ms=APP_SPLASH_DURATION_MS, height=APP_SPLASH_HEIGHT, on_close=None):
    """Show the application's splash briefly and return its Toplevel.

    The splash is generated from the embedded artwork, the application name and the
    theme/identity colour.  The splash image file is only used when APP_SPLASH_USE_FILE
    is set.  An error returns None without blocking application startup.
    """
    splash_path = app_splash_path(app_file)
    generated = (not APP_SPLASH_USE_FILE) or (not splash_path.is_file())

    splash = None
    try:
        splash = tk.Toplevel(root)
        splash.withdraw()
        splash.overrideredirect(True)
        try:
            splash.attributes("-topmost", True)
        except Exception:
            pass

        target_height = max(1, int(height))
        if generated:
            target_width, target_height = _draw_generated_splash(splash, app_file, target_height)
        else:
            if Image is not None and ImageTk is not None:
                with Image.open(splash_path) as source:
                    image = source.convert("RGBA")
                    target_width = max(1, round(image.width * target_height / image.height))
                    resampling = getattr(Image, "Resampling", Image)
                    image = image.resize((target_width, target_height), resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image, master=splash)
            else:
                photo = tk.PhotoImage(master=splash, file=str(splash_path))
                target_width = photo.width()
                target_height = photo.height()

            label = tk.Label(splash, image=photo, borderwidth=0, highlightthickness=0)
            label.pack()
            splash._app_splash_image = photo
        splash.update_idletasks()
        x = max(0, (splash.winfo_screenwidth() - target_width) // 2)
        y = max(0, (splash.winfo_screenheight() - target_height) // 2)
        splash.geometry(f"{target_width}x{target_height}+{x}+{y}")
        splash.deiconify()
        splash.lift()
        splash.update()

        def close_splash():
            try:
                if splash.winfo_exists():
                    splash.destroy()
            except Exception:
                pass
            if callable(on_close):
                try:
                    on_close()
                except Exception:
                    pass

        splash.after(max(1, int(duration_ms)), close_splash)
        return splash
    except Exception:
        try:
            if splash is not None and splash.winfo_exists():
                splash.destroy()
        except Exception:
            pass
        return None


def _process_main_window_rect(pid):
    """Rectangle (x, y, w, h) of pid's visible, real-sized top-level window.

    Returns False while there is no such window yet, and None where this cannot
    be determined (non-Windows), so the caller can fall back to the minimum
    display time.
    """
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        found = []

        def callback(hwnd, _lparam):
            if user32.IsWindowVisible(hwnd):
                owner = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
                if owner.value == pid:
                    rect = wintypes.RECT()
                    user32.GetWindowRect(hwnd, ctypes.byref(rect))
                    if rect.right - rect.left > 100 and rect.bottom - rect.top > 100:
                        found.append((rect.left, rect.top, rect.right - rect.left, rect.bottom - rect.top))
                        return False
            return True

        user32.EnumWindows(enum_proc(callback), 0)
        return found[0] if found else False
    except Exception:
        return None


def _raise_process_main_window(pid):
    """Bring pid's main window to the front with keyboard focus (Windows only).

    Returns True when a window was found and raised, False otherwise.  Never raises.
    The splash process is not the foreground process, so a plain SetForegroundWindow is
    refused; the thread input is attached and the window is cycled through topmost.
    """
    if os.name != "nt":
        return False
    try:
        import ctypes
        from ctypes import wintypes

        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetForegroundWindow.restype = wintypes.HWND
        user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        user32.GetWindowThreadProcessId.restype = wintypes.DWORD
        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.AttachThreadInput.argtypes = [wintypes.DWORD, wintypes.DWORD, wintypes.BOOL]
        user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                        ctypes.c_int, ctypes.c_int, wintypes.UINT]
        user32.BringWindowToTop.argtypes = [wintypes.HWND]
        user32.SetForegroundWindow.argtypes = [wintypes.HWND]
        user32.SetFocus.argtypes = [wintypes.HWND]
        enum_proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        found = []

        def callback(hwnd, _lparam):
            if user32.IsWindowVisible(hwnd):
                owner = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
                if owner.value == pid:
                    rect = wintypes.RECT()
                    user32.GetWindowRect(hwnd, ctypes.byref(rect))
                    if rect.right - rect.left > 100 and rect.bottom - rect.top > 100:
                        found.append(hwnd)
                        return False
            return True

        user32.EnumWindows(enum_proc(callback), 0)
        if not found:
            return False
        hwnd = found[0]
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)                      # SW_RESTORE
        current = kernel32.GetCurrentThreadId()
        foreground = user32.GetForegroundWindow()
        threads = {user32.GetWindowThreadProcessId(hwnd, None)}
        if foreground:
            threads.add(user32.GetWindowThreadProcessId(foreground, None))
        attached = [t for t in threads if t and t != current and user32.AttachThreadInput(current, t, True)]
        try:
            flags = 0x0001 | 0x0002 | 0x0040                # NOSIZE | NOMOVE | SHOWWINDOW
            user32.SetWindowPos(hwnd, wintypes.HWND(-1), 0, 0, 0, 0, flags)   # HWND_TOPMOST
            user32.SetWindowPos(hwnd, wintypes.HWND(-2), 0, 0, 0, 0, flags)   # HWND_NOTOPMOST
            user32.BringWindowToTop(hwnd)
            user32.SetForegroundWindow(hwnd)
            user32.SetFocus(hwnd)
        finally:
            for t in attached:
                user32.AttachThreadInput(current, t, False)
        return True
    except Exception:
        return False


def _process_has_visible_window(pid):
    """True/False/None form of _process_main_window_rect()."""
    rect = _process_main_window_rect(pid)
    return None if rect is None else bool(rect)


def run_splash_process(app_file, parent_pid, min_ms=APP_SPLASH_MIN_MS, timeout_ms=APP_SPLASH_TIMEOUT_MS,
                       height=APP_SPLASH_HEIGHT):
    """Splash-process body: show the splash until the parent app's window is up.

    Closes when the minimum time has passed AND the parent has a visible main
    window, or when the safety timeout expires, whichever comes first.
    """
    min_ms = max(0, int(min_ms))
    timeout_ms = max(min_ms, int(timeout_ms))
    root = tk.Tk()
    root.withdraw()

    def quit_now():
        try:
            root.destroy()
        except Exception:
            pass

    done = []

    def finish():
        """Close the splash and bring the application's main window to the front."""
        if done:
            return
        done.append(True)
        _raise_process_main_window(int(parent_pid))
        quit_now()

    splash = show_app_splash(root, app_file, duration_ms=timeout_ms, height=height, on_close=finish)
    if splash is None:
        quit_now()
        return
    started = time.monotonic()
    moved = []

    def center_over(rect):
        try:
            x, y, w, h = rect
            splash.update_idletasks()
            sw, sh = splash.winfo_width(), splash.winfo_height()
            splash.geometry(f"+{max(0, x + (w - sw) // 2)}+{max(0, y + (h - sh) // 2)}")
            splash.lift()
        except Exception:
            pass

    def poll():
        elapsed = (time.monotonic() - started) * 1000
        if elapsed >= timeout_ms:
            finish()
            return
        rect = _process_main_window_rect(int(parent_pid))
        if rect is None:
            if elapsed >= min_ms:
                finish()
                return
        elif rect:
            if not moved:
                moved.append(True)
                center_over(rect)
            if elapsed >= min_ms:
                finish()
                return
        root.after(100, poll)

    root.after(100, poll)
    try:
        root.mainloop()
    except Exception:
        pass


def launch_app_splash(app_file, min_ms=APP_SPLASH_MIN_MS, timeout_ms=APP_SPLASH_TIMEOUT_MS,
                      height=APP_SPLASH_HEIGHT):
    """Start the splash in its own process and return immediately.

    Returns the Popen object, or None when no splash could be started (frozen
    executable, CC_SPLASH=0, spawn failure).  Never raises, never blocks.

    One splash per process: if the splash was already started (automatically when
    ui_theme was imported, or by an earlier call) that same Popen is returned and
    the new arguments are ignored, so an application never shows it twice.
    """
    try:
        if getattr(sys, "frozen", False) or _env_off("CC_SPLASH"):
            return None
        if getattr(builtins, "_cc_splash_launched", False):
            return getattr(builtins, "_cc_splash_process", None)
        python = sys.executable
        if os.name == "nt":
            windowless = Path(python).with_name("pythonw.exe")
            if windowless.is_file():
                python = str(windowless)
        command = [
            python, str(Path(__file__).resolve()), "--splash",
            str(Path(app_file).resolve()), str(os.getpid()),
            str(int(min_ms)), str(int(timeout_ms)), str(int(height)),
        ]
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
        process = subprocess.Popen(
            command,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=flags, close_fds=True,
        )
        builtins._cc_splash_launched = True
        builtins._cc_splash_process = process
        return process
    except Exception:
        return None


def apply_app_icon(root, app_file):
    """Apply the application's icon to a Tk/Toplevel window.

    A same-stem .ico wins (Song_Format.py -> Song_Format.ico).  When there is none,
    or it cannot be applied, the fallback icon is applied instead: splash.png /
    logo.png from the application folder if roughly square, otherwise the embedded
    artwork with a corner dot (theme accent, hue shifted by the app name).
    Nothing here can block startup.  Returns the icon Path when a real .ico was
    applied, otherwise None (the fallback may still have been applied).
    """
    set_app_identity(app_file)      # no-op once set; gives the taskbar button its own identity
    try:
        icon_path = app_icon_path(app_file)
        if icon_path.is_file():
            root.iconbitmap(default=str(icon_path))
            root.winfo_toplevel()._cc_icon_state = "real"
            return icon_path
    except Exception:
        pass
    if not _env_off("CC_ICON"):
        apply_fallback_icon(root, app_file)
    return None


def _rgb16_to_8(rgb16):
    return tuple(max(0, min(255, round(value / 257))) for value in rgb16)


def _resolve_rgb(root, color):
    """Resolve Tk named/hex colours into 8-bit RGB."""
    try:
        return _rgb16_to_8(root.winfo_rgb(str(color)))
    except Exception:
        text = str(color or "").strip()
        if re.fullmatch(r"#[0-9a-fA-F]{6}", text):
            return tuple(int(text[i:i + 2], 16) for i in (1, 3, 5))
        return (127, 127, 127)


def _relative_luminance(rgb):
    def channel(value):
        value = value / 255.0
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(value) for value in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(rgb_a, rgb_b):
    a = _relative_luminance(rgb_a)
    b = _relative_luminance(rgb_b)
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def _best_black_or_white(root, background):
    bg = _resolve_rgb(root, background)
    black = (0, 0, 0)
    white = (255, 255, 255)
    return "#000000" if _contrast_ratio(bg, black) >= _contrast_ratio(bg, white) else "#ffffff"


def _readable_text(root, foreground, background, minimum=4.5):
    """Keep requested text when readable, otherwise force black or white."""
    fg = _resolve_rgb(root, foreground)
    bg = _resolve_rgb(root, background)
    if _contrast_ratio(fg, bg) >= minimum:
        return foreground
    return _best_black_or_white(root, background)


def _blend_rgb(rgb_a, rgb_b, amount):
    return tuple(a + (b - a) * amount for a, b in zip(rgb_a, rgb_b))


def _rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in rgb)


def _derive_row_colors(root, palette):
    """Return (evenrow, oddrow) hex colours derived from a palette.

    Even rows keep the field colour so a table looks exactly as before.  Odd
    rows are a subtle tint of the theme's own panel colour (or, for themes whose
    panel is too close to the field, of the text colour).  The stripe is kept
    visible but quiet, and text must stay readable on it.
    """
    field = _resolve_rgb(root, palette.get("field", "#ffffff"))
    panel = _resolve_rgb(root, palette.get("panel", "#dddddd"))
    fg = _resolve_rgb(root, palette.get("fg", "#000000"))
    target = 1.22 if _relative_luminance(field) < 0.2 else 1.10
    for base, limit in ((panel, 0.70), (fg, 0.30)):
        step = 0.0
        while step <= limit:
            odd = _blend_rgb(field, base, step)
            if _contrast_ratio(field, odd) >= target and _contrast_ratio(fg, odd) >= 4.5:
                return _rgb_to_hex(field), _rgb_to_hex(odd)
            step += 0.01
    return _rgb_to_hex(field), _rgb_to_hex(field)


def _ensure_row_colors(root, palette):
    """Fill or repair evenrow/oddrow so Treeview text is always readable."""
    derived_even, derived_odd = _derive_row_colors(root, palette)
    fg = _resolve_rgb(root, palette.get("fg", "#000000"))
    for key, fallback in (("evenrow", derived_even), ("oddrow", derived_odd)):
        value = palette.get(key)
        if not value or _contrast_ratio(fg, _resolve_rgb(root, value)) < 4.5:
            palette[key] = fallback
    return palette


def _ensure_palette_contrast(root, palette):
    """Return a copy with safe text colours for every important UI surface."""
    c = dict(palette)
    c["fg"] = _readable_text(root, c.get("fg", "#000000"), c.get("field", "#ffffff"))
    c["selected_fg"] = _readable_text(
        root, c.get("selected_fg", "#ffffff"), c.get("selected", "#000000")
    )
    c["heading_fg"] = _readable_text(root, c.get("fg", "#000000"), c.get("panel", "#ffffff"))
    c["label_fg"] = _readable_text(root, c.get("fg", "#000000"), c.get("bg", "#ffffff"))
    c["button_fg"] = _readable_text(root, c.get("fg", "#000000"), c.get("panel", "#ffffff"))
    # Alternating Treeview rows: explicit per-theme values are kept; missing or
    # unreadable ones are derived.  Applications read colors["evenrow"/"oddrow"].
    _ensure_row_colors(root, c)
    return c


def theme_palette(theme_name=DEFAULT_THEME):
    """Return a raw copy of a normalized theme palette for shared consumers."""
    return dict(THEMES[normalize_theme_name(theme_name)])


def theme_palette_safe(root, theme_name=DEFAULT_THEME):
    """Return a palette with runtime contrast correction for the current Tk display."""
    return _ensure_palette_contrast(root, theme_palette(theme_name))


def theme_row_colors(root, theme_name=DEFAULT_THEME):
    """Return (evenrow, oddrow) for a theme, contrast-checked for this display."""
    c = theme_palette_safe(root, theme_name)
    return c["evenrow"], c["oddrow"]


# Compatibility names used by a few older UI-Choices implementations.
get_theme_names = theme_names
list_themes = theme_names


def apply_theme(root, theme_name=DEFAULT_THEME, options=None, density=DEFAULT_DENSITY):
    name = normalize_theme_name(theme_name)
    c = dict(THEMES[name])
    if options:
        c.update(options)
    c = _ensure_palette_contrast(root, c)
    density_name = normalize_density_name(density)
    d = DENSITIES[density_name]

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    root.configure(bg=c["bg"])
    style.configure("TFrame", background=c["bg"])
    style.configure("TLabel", background=c["bg"], foreground=c["label_fg"])
    style.configure(
        "TButton", background=c["panel"], foreground=c["button_fg"], borderwidth=1,
        padding=d["button_padding"], relief="flat"
    )
    style.map(
        "TButton",
        background=[("pressed", c["button_pressed"]), ("active", c["button_hover"])],
        foreground=[("disabled", c["muted"]), ("active", c["button_fg"]), ("pressed", c["button_fg"])],
    )
    style.configure(
        "TEntry", fieldbackground=c["field"], foreground=c["fg"], insertcolor=c["fg"], padding=d["entry_padding"]
    )
    # Comboboxes need explicit state maps on Windows.  Without these, the
    # readonly field can inherit white foreground on a white native field.
    style.configure(
        "TCombobox",
        fieldbackground=c["field"], background=c["panel"], foreground=c["fg"],
        selectbackground=c["selected"], selectforeground=c["selected_fg"],
        arrowcolor=c["fg"],
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", c["field"]), ("disabled", c["panel"])],
        foreground=[("readonly", c["fg"]), ("disabled", c["muted"])],
        selectbackground=[("readonly", c["selected"])],
        selectforeground=[("readonly", c["selected_fg"])],
        background=[("readonly", c["panel"]), ("active", c["button_hover"])],
        arrowcolor=[("readonly", c["fg"]), ("disabled", c["muted"])],
    )

    # ttk.Combobox uses a separate Tk Listbox for its drop-down on Windows;
    # ttk.Style does not style that pop-down, so set the option database too.
    try:
        root.option_add("*TCombobox*Listbox.background", c["field"])
        root.option_add("*TCombobox*Listbox.foreground", c["fg"])
        root.option_add("*TCombobox*Listbox.selectBackground", c["selected"])
        root.option_add("*TCombobox*Listbox.selectForeground", c["selected_fg"])
    except Exception:
        pass
    style.configure("TNotebook", background=c["bg"], borderwidth=0)

    # Unselected tabs stay compact; the selected tab is deliberately larger and more prominent.
    style.configure(
        "TNotebook.Tab", background=c["panel"], foreground=c["button_fg"], borderwidth=0,
        padding=d["tab_padding"]
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", c["selected"]), ("active", c["button_hover"])],
        foreground=[("selected", c["selected_fg"]), ("active", c["button_fg"])],
        padding=[("selected", d["selected_tab_padding"]), ("!selected", d["tab_padding"])],
    )

    # Treeview colours are explicitly contrast-checked.  This avoids the
    # white-on-white / black-on-dark failures that native ttk state maps can
    # otherwise introduce on Windows.
    #
    # IMPORTANT: map only the "selected" state.  A ("!selected", colour) entry
    # here overrides every row tag, so evenrow/oddrow striping (and any tag
    # background/foreground an application sets) silently never renders.  The
    # unselected colours come from configure() above.
    style.configure(
        "Treeview", background=c["field"], fieldbackground=c["field"], foreground=c["fg"],
        borderwidth=0, rowheight=d["tree_rowheight"]
    )
    style.map(
        "Treeview",
        background=[("selected", c["selected"])],
        foreground=[("selected", c["selected_fg"])],
    )
    # cc_treeviews reads these when an application has no owner.colors/vc.colors.
    try:
        style.configure("Treeview", evenrow=c["evenrow"], oddrow=c["oddrow"])
    except Exception:
        pass
    style.configure(
        "Treeview.Heading", background=c["panel"], foreground=c["heading_fg"], borderwidth=0,
        padding=d["tree_heading_padding"]
    )
    style.map(
        "Treeview.Heading",
        background=[("active", c["button_hover"]), ("!active", c["panel"])],
        foreground=[("active", _readable_text(root, c["heading_fg"], c["button_hover"])),
                    ("!active", c["heading_fg"])],
    )
    style.configure("TLabelframe", background=c["bg"], foreground=c["fg"], borderwidth=1)
    style.configure("TLabelframe.Label", background=c["bg"], foreground=c["muted"])
    style.configure("TRadiobutton", background=c["bg"], foreground=c["fg"])
    style.map("TRadiobutton", background=[("active", c["bg"])], foreground=[("active", c["fg"])])
    _remember_theme_and_icon(root, c)
    return c


# Backward-compatible name while the other apps are migrated one by one.
def apply_dark_theme(root, options=None, density=DEFAULT_DENSITY):
    return apply_theme(root, DEFAULT_THEME, options=options, density=density)


# ══════════════════════════════════════════════════════════════════════════════
# Palette builder, generated themes and "my themes"
#
# Three levels of detail, matching the UI Choices Theme sub-tabs:
#   1. QUICK_THEMES        a short curated set for people who just want to pick one
#   2. THEMES              the full catalogue (hand-written themes above + the
#                          generated families below), filtered by tag words
#   3. build_palette()     make a theme from hue / saturation / mode, optionally
#                          saved as "My ..." with save_custom_theme()
#
# Every generated palette has the same keys as the hand-written themes, including
# evenrow / oddrow, and is contrast-checked when it is built.  Existing theme
# names and numbers never change; new themes are appended.
# ══════════════════════════════════════════════════════════════════════════════

THEME_MODES = ("light", "medium", "dark")

# surface recipes: (lightness, saturation_base, saturation_gain)
# final HLS saturation = base + gain * (saturation / 100)
_RECIPES = {
    "light": {
        "bg": (0.92, 0.25, 0.70), "panel": (0.80, 0.30, 0.70), "field": (0.985, 0.25, 0.75),
        "fg": 0.12, "selected": 0.36, "selected_s": (0.35, 0.45),
    },
    "medium": {
        "bg": (0.38, 0.18, 0.55), "panel": (0.30, 0.20, 0.55), "field": (0.21, 0.18, 0.50),
        "fg": 0.97, "selected": 0.58, "selected_s": (0.40, 0.45),
    },
    "dark": {
        "bg": (0.13, 0.30, 0.55), "panel": (0.22, 0.30, 0.55), "field": (0.17, 0.28, 0.50),
        "fg": 0.94, "selected": 0.46, "selected_s": (0.35, 0.40),
    },
}


def _hls_hex(hue, lightness, saturation):
    r, g, b = colorsys.hls_to_rgb((hue % 360) / 360.0, min(1.0, max(0.0, lightness)),
                                  min(1.0, max(0.0, saturation)))
    return _rgb_to_hex((r * 255, g * 255, b * 255))


def _hex_hls(color):
    rgb = _resolve_rgb(None, color)
    h, l, s = colorsys.rgb_to_hls(*(v / 255.0 for v in rgb))
    return h * 360.0, l, s


def _contrast(color_a, color_b):
    return _contrast_ratio(_resolve_rgb(None, color_a), _resolve_rgb(None, color_b))


def _mix(color_a, color_b, amount):
    return _rgb_to_hex(_blend_rgb(_resolve_rgb(None, color_a), _resolve_rgb(None, color_b), amount))


def _clean_number(value, low, high, default):
    try:
        return max(low, min(high, float(value)))
    except Exception:
        return default


def build_palette(hue=210, saturation=50, mode="light", accent_shift=0):
    """Return a complete theme palette made from a few simple inputs.

    hue          0-359   colour wheel position of the surfaces
    saturation   0-100   how strongly background and panels carry the hue
    mode         "light", "medium" or "dark"
    accent_shift -180..180 degrees: rotates the selection colour away from the
                 surface hue (0 = same colour, about 180 = complementary)

    The result has every key a hand-written theme has (bg, panel, field, fg,
    muted, selected, selected_hover, selected_fg, border, button_hover,
    button_pressed, evenrow, oddrow).  Text contrast is checked here, so even
    extreme slider values give a readable palette.  No Tk root is needed.
    """
    hue = _clean_number(hue, 0, 360, 210) % 360
    s = _clean_number(saturation, 0, 100, 50) / 100.0
    shift = _clean_number(accent_shift, -180, 180, 0)
    mode = str(mode or "light").strip().lower()
    if mode not in _RECIPES:
        mode = "light"
    r = _RECIPES[mode]
    light = mode == "light"

    def surface(key, shift_l=0.0):
        lum, base, gain = r[key]
        return _hls_hex(hue, lum + shift_l, base + gain * s)

    def best_text(bg_c, panel_c, field_c):
        # Tinted near-black / near-white, pushed until it reads on every surface.
        text_l = r["fg"]
        text_s = 0.35 if light else 0.25
        text = _hls_hex(hue, text_l, text_s)
        for _ in range(60):
            if min(_contrast(text, x) for x in (bg_c, panel_c, field_c)) >= 6.0:
                break
            text_l += -0.01 if light else 0.01
            text = _hls_hex(hue, text_l, text_s)
        return text

    # If text alone cannot reach a comfortable contrast (luminous hues such as green
    # or yellow in medium mode), move the surfaces away from the text colour a little.
    shift_l = 0.0
    for _ in range(40):
        bg, panel, field = surface("bg", shift_l), surface("panel", shift_l), surface("field", shift_l)
        fg = best_text(bg, panel, field)
        if min(_contrast(fg, x) for x in (bg, panel, field)) >= 5.0:
            break
        shift_l += 0.01 if light else -0.01

    # Selection colour: must carry text and stand out from the table field.
    sel_hue = hue + shift
    sel_base, sel_gain = r["selected_s"]
    sel_s = sel_base + sel_gain * s
    sel_l = r["selected"]
    selected = _hls_hex(sel_hue, sel_l, sel_s)
    selected_fg = "#ffffff"
    for _ in range(60):
        if _contrast(selected_fg, selected) >= 4.5:
            break
        sel_l -= 0.01
        selected = _hls_hex(sel_hue, sel_l, sel_s)
    if _contrast(selected, field) < 1.8:
        # The darker route landed too close to the field; use dark text and a lighter selection.
        selected_fg = "#000000"
        sel_l = max(sel_l, 0.50)
        selected = _hls_hex(sel_hue, sel_l, sel_s)
        for _ in range(60):
            if _contrast(selected_fg, selected) >= 4.5 and _contrast(selected, field) >= 1.8:
                break
            sel_l += 0.01
            selected = _hls_hex(sel_hue, sel_l, sel_s)
    hh, hl, hs = _hex_hls(selected)
    selected_hover = _hls_hex(hh, hl + 0.08, hs)
    if _contrast(selected_fg, selected_hover) < 3.0:
        selected_hover = selected

    # Muted text (labelframe titles, disabled text): quieter than fg, still readable on bg.
    muted = fg
    for amount in (0.35, 0.28, 0.20, 0.12, 0.06, 0.0):
        candidate = _mix(fg, bg, amount)
        if _contrast(candidate, bg) >= 4.5 and _contrast(candidate, panel) >= 3.5:
            muted = candidate
            break

    border = _mix(panel, fg, 0.25)

    # Button states: keep the text readable in hover and pressed.
    text_on_panel = _readable_text(None, fg, panel)
    hover_target, pressed_target = (field, "#000000") if light else ("#ffffff", "#ffffff")
    hover_amount, pressed_amount = (0.50, 0.10) if light else (0.10, 0.18)
    button_hover = _mix(panel, hover_target, hover_amount)
    button_pressed = _mix(panel, pressed_target, pressed_amount)
    for _ in range(12):
        if _contrast(text_on_panel, button_hover) >= 4.5:
            break
        hover_amount *= 0.7
        button_hover = _mix(panel, hover_target, hover_amount)
    for _ in range(12):
        if _contrast(text_on_panel, button_pressed) >= 4.5:
            break
        pressed_amount *= 0.7
        button_pressed = _mix(panel, pressed_target, pressed_amount)

    palette = {
        "bg": bg, "panel": panel, "field": field, "fg": fg,
        "muted": muted, "selected": selected, "selected_hover": selected_hover,
        "selected_fg": selected_fg, "border": border,
        "button_hover": button_hover, "button_pressed": button_pressed,
    }
    palette["evenrow"], palette["oddrow"] = _derive_row_colors(None, palette)
    return palette


def finish_palette(root, palette):
    """Public wrapper: contrast-correct any palette for this display, as apply_theme does."""
    return _ensure_palette_contrast(root, dict(palette))


def _generated_tags(hue, saturation, mode, accent_shift=0, extra=()):
    tags = set(extra)
    tags.add({"light": "Light", "medium": "Medium", "dark": "Dark"}.get(mode, "Light"))
    hue = float(hue) % 360
    if float(saturation) >= 80:
        tags.add("Vivid")
    if float(saturation) <= 12:
        tags.add("Neutral")
    elif hue <= 70 or hue >= 300:
        tags.add("Warm")
    else:
        tags.add("Cool")
    if abs(((float(accent_shift) + 180) % 360) - 180) >= 120:
        tags.add("Complementary")
    return tuple(word for word in THEME_FILTER_WORDS if word in tags)


def register_generated_theme(name, hue, saturation, mode, accent_shift=0, extra_tags=()):
    """Build a palette and add it to the shared catalogue.  Returns the theme name."""
    name = str(name)
    THEMES[name] = build_palette(hue, saturation, mode, accent_shift)
    THEME_TAGS[name] = _generated_tags(hue, saturation, mode, accent_shift, extra_tags)
    THEME_NUMBERS.setdefault(name, len(THEME_NUMBERS) + 1)
    return name


# name, hue, saturation, mode, accent_shift
# Surfaces carry the colour here (unlike the older pastel themes, where mostly the
# selection colour was strong).  Edit a row to retune a theme; add a row for a new one.
GENERATED_THEMES = (
    # Bright: light themes with clearly coloured panels
    ("Bright Ocean", 205, 90, "light", 0),
    ("Bright Lime", 90, 90, "light", 0),
    ("Bright Tangerine", 28, 95, "light", 0),
    ("Bright Berry", 330, 85, "light", 0),
    ("Bright Violet", 265, 85, "light", 0),
    ("Bright Aqua", 180, 90, "light", 0),
    ("Bright Sun", 50, 95, "light", 0),
    ("Bright Cherry", 355, 90, "light", 0),
    ("Bright Sky Coral", 200, 80, "light", 150),
    ("Bright Mint Plum", 150, 80, "light", -150),
    # Paper and stone: calm light neutrals
    ("Paper White", 45, 6, "light", 0),
    ("Paper Sepia", 36, 35, "light", 0),
    ("Stone Grey", 30, 7, "light", 0),
    ("Cloud Grey", 215, 9, "light", 0),
    ("Linen", 28, 20, "light", 0),
    # Medium: mid-tone coloured chrome with a darker table
    ("Medium Ocean", 210, 60, "medium", 0),
    ("Medium Forest", 140, 50, "medium", 0),
    ("Medium Plum", 300, 45, "medium", 0),
    ("Medium Terracotta", 15, 55, "medium", 0),
    ("Medium Slate", 215, 30, "medium", 0),
    ("Medium Teal", 178, 55, "medium", 0),
    ("Medium Rose", 345, 50, "medium", 0),
    ("Medium Amber", 38, 65, "medium", 0),
    ("Medium Indigo", 245, 50, "medium", 0),
    ("Medium Olive", 75, 45, "medium", 0),
    ("Medium Crimson", 355, 60, "medium", 0),
    ("Medium Steel", 205, 25, "medium", 0),
    ("Medium Grey", 220, 7, "medium", 0),
    ("Medium Ocean Sunset", 210, 60, "medium", 150),
    # Deep: dark themes with enough colour to tell them apart
    ("Deep Ocean", 215, 75, "dark", 0),
    ("Deep Forest", 140, 65, "dark", 0),
    ("Deep Plum", 300, 60, "dark", 0),
    ("Deep Ember", 15, 75, "dark", 0),
    ("Deep Teal", 180, 70, "dark", 0),
    ("Deep Indigo", 250, 70, "dark", 0),
    ("Deep Wine", 345, 65, "dark", 0),
    ("Deep Olive", 75, 55, "dark", 0),
    ("Deep Rose", 335, 55, "dark", 0),
    ("Deep Cobalt", 225, 85, "dark", 0),
    ("Deep Moss", 110, 50, "dark", 0),
    ("Deep Amber", 38, 70, "dark", 0),
    # Night and terminal: dark and vivid
    ("Night Cyan", 185, 95, "dark", 0),
    ("Night Magenta", 315, 95, "dark", 0),
    ("Night Lime", 95, 90, "dark", 0),
    ("Night Orange", 25, 95, "dark", 0),
    ("Terminal Green", 130, 80, "dark", 0),
    ("Terminal Amber", 38, 85, "dark", 0),
)

for _spec in GENERATED_THEMES:
    register_generated_theme(*_spec)
del _spec

# Level 1 of the progressive choice: a short set that covers dark / medium / light,
# several hues, and one high-contrast option.
QUICK_THEMES = (
    "Graphite", "Deep Ocean", "Deep Forest", "Medium Ocean",
    "Medium Terracotta", "Medium Plum", "Pastel Blue", "Pastel Green",
    "Paper Sepia", "Bright Tangerine", "Bright Berry", "High Contrast Black",
)


def quick_theme_names():
    """The short default set shown first in UI Choices."""
    return tuple(name for name in QUICK_THEMES if name in THEMES)


# ── Where the app lives, and its layered settings ─────────────────────────────
# Everything is relative to the app itself: the exe's folder when frozen, the main
# script's folder otherwise.  Settings come from two layers, the later one wins:
#   1. ui_choices_global.json - the baseline shipped with this module (bundled into an exe)
#   2. <app>.json             - the app's own file beside it; the only file an app writes
def main_app_file():
    """The running application's main .py/.pyw file, or None (REPL, tests, frozen, tools)."""
    try:
        main = sys.modules.get("__main__")
        path = Path(getattr(main, "__file__", "") or "")
        if not path.name or path.suffix.lower() not in (".py", ".pyw") or path.name == "__main__.py":
            return None
        if "site-packages" in {part.lower() for part in path.parts}:
            return None
        resolved = path.resolve()
        if Path(sys.argv[0]).resolve() != resolved:      # pytest, python -m ..., etc.
            return None
        return resolved
    except Exception:
        return None


def app_dir():
    """The folder the app runs from: the exe's folder when frozen, else the main script's."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    main = main_app_file()
    return main.parent if main else Path(__file__).resolve().parent


def app_stem():
    """The name the app's files share (<stem>.json): the exe when frozen, else the main script.
    Empty when the app is not known (REPL, tests, tools)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).stem
    main = main_app_file()
    return main.stem if main else ""


def bundle_dir():
    """Where read-only files shipped with this module are: the exe's bundle when frozen,
    otherwise the folder holding ui_theme.py."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", None) or Path(sys.executable).parent)
    return Path(__file__).resolve().parent


def read_json(path, default=None):
    """JSON from a file, or `default` when it is missing or damaged.  Never raises."""
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def _merge_dicts(base, over):
    merged = dict(base)
    for key, value in over.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _merge_dicts(merged[key], value)
        else:
            merged[key] = value
    return merged


def baseline_config():
    """The baseline ui_choices_global.json shipped with this module (read-only)."""
    data = read_json(bundle_dir() / "ui_choices_global.json", {})
    return data if isinstance(data, dict) else {}


def app_config():
    """The app's own <app>.json beside it, or {} when there is none."""
    stem = app_stem()
    data = read_json(app_dir() / f"{stem}.json", {}) if stem else {}
    return data if isinstance(data, dict) else {}


def layered_config():
    """Baseline settings with the app's own <app>.json on top."""
    return _merge_dicts(baseline_config(), app_config())


# ── My themes: the baseline's, plus the ones saved in the app's own settings ──
CUSTOM_THEME_PREFIX = "My "


def custom_theme_name(name):
    """Return the catalogue name a builder theme is saved under (always 'My ...')."""
    text = re.sub(r"[^A-Za-z0-9 \-]", "", str(name or "")).strip()[:30].strip()
    if not text:
        text = "Custom"
    return text if text.startswith(CUSTOM_THEME_PREFIX) else CUSTOM_THEME_PREFIX + text


def _read_custom_themes():
    """The baseline's 'My ...' themes plus the app's own; the app's win on a name clash."""
    found = {}
    for source in (baseline_config(), app_config()):
        items = source.get("custom_themes")
        for item in items if isinstance(items, list) else []:
            if isinstance(item, dict):
                found[custom_theme_name(item.get("name"))] = item
    return list(found.values())


def load_custom_themes():
    """Register saved 'My ...' themes.  Missing or damaged files never stop start-up."""
    loaded = []
    for item in _read_custom_themes():
        try:
            name = custom_theme_name(item.get("name"))
            register_generated_theme(
                name, item.get("hue", 210), item.get("saturation", 50),
                item.get("mode", "light"), item.get("accent_shift", 0), extra_tags=("Custom",),
            )
            loaded.append(name)
        except Exception:
            continue
    return tuple(loaded)


def save_custom_theme(name, hue, saturation, mode, accent_shift=0, config=None):
    """Add a builder theme to the app's own settings and register it now.

    `config` is the app's settings dict, the one it saves to <app>.json.  The theme goes
    into config["custom_themes"] and the caller saves it, so the app stays the only writer
    of that file.  Returns the theme name ('My ...'), or None when no config was given.
    """
    if not isinstance(config, dict):
        return None
    final = custom_theme_name(name)
    entry = {
        "name": final, "hue": round(_clean_number(hue, 0, 360, 210)) % 360,
        "saturation": round(_clean_number(saturation, 0, 100, 50)),
        "mode": str(mode).lower() if str(mode).lower() in THEME_MODES else "light",
        "accent_shift": round(_clean_number(accent_shift, -180, 180, 0)),
    }
    items = config.get("custom_themes")
    items = [item for item in (items if isinstance(items, list) else [])
             if isinstance(item, dict) and custom_theme_name(item.get("name")) != final]
    items.append(entry)
    config["custom_themes"] = items
    register_generated_theme(
        final, entry["hue"], entry["saturation"], entry["mode"], entry["accent_shift"],
        extra_tags=("Custom",),
    )
    return final


def custom_theme_names():
    return tuple(name for name in THEMES if name.startswith(CUSTOM_THEME_PREFIX))


load_custom_themes()



# ══════════════════════════════════════════════════════════════════════════════
# App identity: fallback icon, fallback splash and automatic splash
#
# Nothing here needs an application to ask.  Applications may still supply:
#   <app>.ico            real icon (wins; same stem as the main .py)
#   <app>_splash.png     real splash (wins)
#   splash.png / logo.png  in the application folder: used as the splash when there
#                        is no <app>_splash.png, and (if roughly square) as the
#                        large icon when there is no <app>.ico
# Otherwise:
#   icon   embedded artwork + a corner dot (theme accent, hue rotated by the app name)
#   splash generated: artwork, the application name and a corner in the same colour
#   start  the splash starts when this module is first imported unless the
#          application already started it (it is never shown twice)
#   taskbar  on Windows each app gets its own taskbar identity (AppUserModelID)
#          when this module is first imported, so its taskbar button shows its own
#          icon and is not merged into one "Python" button
# Opt out: environment CC_SPLASH=0 / CC_ICON=0 / CC_APP_ID=0, a sidecar <app>.nosplash file, or
# startup.splash_auto=false / splash_duration_ms=0 in ui_choices_global.json.
# ══════════════════════════════════════════════════════════════════════════════

GENERIC_ART_NAMES = ("splash.png", "logo.png")
ICON_SIZES = (16, 24, 32, 48, 64, 128)

_ART_CORNER_BG = (39, 32, 48)   # artwork colour around the bottom-right corner
_DOT_CENTRE = 107               # dot centre (x and y) on the 128 px artwork
_DOT_RADIUS = 17
_DOT_RING = 3
_ART_PNG_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAIAAAACACAMAAAD04JH5AAADAFBMVEX///////r///P//+/8//P9/fL5+fH+/+r8++r9/eT8"
    "+uP8+OT79974+OX49uL79OL59OH49OH39OL39OD59N339N729N3289758t738t728d737tf44ML09eP08+D08t/y8ODz8Nrz"
    "7t3u7uLy7tjw7Nrx4Mrm7OTk593i5Nvd3tXZ1szP29vP0s7My8W+ys2T09/juKC+vbi2u7y0srGpvMqevM+hssLxnXTDoIjz"
    "gljEgmKkqK6ioqSelpWOudCOr8qOqsGNnrGCr85rr8p/nbpmnLGOkpmKiJiLiYeCfX54gYxZh5zzb0z2Wk3/RUL1R0T/QD//"
    "Pj35Pz7PbFixbWZ9dnmIaVjFVFzLRFSPTlBucntsa3FoZGllXmFbaXxGa4JRWmhZU1dOUV1VR0g6T2E8RVI+P0z+Oj33OUH+"
    "OTn6ODj+Mzf4Mzn4KjXZNT/ZKEC0LkOPM0GKJTdoKzc/OEJELjQxNEQuLDc3JjIrJDQqJTE2IjMqIzIqITMqITIqIS0qIDAo"
    "JjQpIy8pIjMpIjIoIjMoIjApIi4oIi4oIiwpITIoITIoITEoIS8oIDEoIDAnJTQnIi8nITAnIS0nISwnIDMnIDInIDEnIDAn"
    "IC8fLD8kIzIlIjEmITAlITEmIS4iIS8mIDEmIC8mIC0kIC8hIC7vFzvRE1L0BEPQBke2E0a7BEOJFTyJBTBgGS9FGS9nCi1H"
    "CiQyGysoHi4uFScxCR8mHzImHzEmHzAmHy8mHy4mHC0lHy8lHjElHjAlHi8lHi4lHi0lHS8lGiwkHy8kHi8jHi0iHi4kHTAk"
    "HS8kHS4iHS8kHS0jHS0jHiwjHSsjHC4kHC0jHCwjGy0iGyskGisjGisjGioiGishHy8hHS4hHSsgHCwhGywhGiohGigfHS4f"
    "GywfGykeGiocGywWGy8gGSsfGCgcGSscGSYfFyccFyceFCUZFyYYFCQYEiUXEh8UFigUEiENFSkaDyAUDh4SDyASDhwVCx0W"
    "BhcQDR0PCRoKDB0KBBQBAQqLiKXNAAAtSUlEQVR42o2cCSDU6f/459jMyFG5ikLjyD0yOUqMEHJ3MJX7VioaDDbZdrt8t5Ja"
    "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"
)


def _env_off(name):
    return os.environ.get(name, "").strip().lower() in ("0", "off", "false", "no")


APP_ID_COMPANY = "mrBmulti"


def _is_windows():
    return os.name == "nt"


def app_user_model_id(app_file):
    """The Windows taskbar identity for an app: 'mrBmulti.<script name>' (letters, digits, . _ -)."""
    stem = re.sub(r"[^A-Za-z0-9_.\-]", "_", Path(app_file).stem)[:100] or "app"
    return f"{APP_ID_COMPANY}.{stem}"


def _get_explicit_app_id():
    """Windows: the AppUserModelID this process already set explicitly, or None."""
    try:
        import ctypes
        getter = ctypes.windll.shell32.GetCurrentProcessExplicitAppUserModelID
        getter.argtypes = [ctypes.POINTER(ctypes.c_void_p)]
        getter.restype = ctypes.c_long
        pointer = ctypes.c_void_p()
        if getter(ctypes.byref(pointer)) == 0 and pointer.value:
            value = ctypes.wstring_at(pointer.value)
            ctypes.windll.ole32.CoTaskMemFree(ctypes.c_void_p(pointer.value))
            return value or None
    except Exception:
        pass
    return None


def _set_explicit_app_id(app_id):
    """Windows: set this process's AppUserModelID.  True on success."""
    try:
        import ctypes
        from ctypes import wintypes
        setter = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        setter.argtypes = [wintypes.LPCWSTR]
        setter.restype = ctypes.c_long
        return setter(app_id) == 0
    except Exception:
        return False


def set_app_identity(app_file=None):
    """Give this process its own Windows taskbar identity.  Returns the ID in effect, or None.

    A script run by python.exe / pythonw.exe has no identity of its own, so Windows
    files its taskbar button under Python's: the button can keep Python's icon, and
    several cc apps can be merged into one button.  An explicit AppUserModelID
    ('mrBmulti.<script name>') gives each app its own button, which then shows the
    window icon.  It must be set before the first window is shown, so it runs when
    this module is first imported (apply_app_icon() repeats it as a safety net).

    Does nothing off Windows, with CC_APP_ID=0, or when the application already set
    its own identity (that one is left alone).  Never raises.
    """
    try:
        if not _is_windows() or _env_off("CC_APP_ID"):
            return None
        done = getattr(builtins, "_cc_app_id", None)
        if done:
            return done
        main = Path(app_file).resolve() if app_file else main_app_file()
        if main is None:
            return None
        existing = _get_explicit_app_id()
        if existing:
            builtins._cc_app_id = existing
            return existing
        app_id = app_user_model_id(main)
        if _set_explicit_app_id(app_id):
            builtins._cc_app_id = app_id
            return app_id
    except Exception:
        pass
    return None


def app_display_name(app_file):
    """suno_vtt.py -> 'Suno Vtt'.  Words that already have capitals are kept."""
    words = re.split(r"[\s_\-]+", Path(app_file).stem)
    return " ".join(w if any(ch.isupper() for ch in w) else w.capitalize() for w in words if w) or "Application"


def app_generic_art_path(app_file):
    """splash.png / logo.png in the application folder, if present."""
    try:
        folder = Path(app_file).resolve().parent
        for name in GENERIC_ART_NAMES:
            candidate = folder / name
            if candidate.is_file():
                return candidate
    except Exception:
        pass
    return None


def app_name_hue_shift(app_file):
    """Stable hue rotation derived from the app name: -180..+165 degrees in 24 steps of 15."""
    digest = hashlib.md5(Path(app_file).stem.lower().encode("utf-8")).digest()
    return (digest[0] % 24 - 12) * 15


def app_name_light_step(app_file):
    """Stable brightness step derived from the app name: -1, 0 or +1 (about 6% each)."""
    digest = hashlib.md5(Path(app_file).stem.lower().encode("utf-8")).digest()
    return digest[1] % 3 - 1


def app_identity_colour(root, colors, app_file):
    """Corner/dot colour: the theme's accent, with hue and brightness shifted by the app name.

    The theme sets the starting colour, saturation and brightness; the app name
    rotates the hue (24 steps) and nudges the brightness (3 steps), so apps on the
    same theme get 72 possible dot colours.  Everything stays in a range that
    always reads against the artwork.
    """
    accent = (colors or {}).get("selected") or "#5f6b7a"
    red, green, blue = _resolve_rgb(root, accent)
    hue, lightness, saturation = colorsys.rgb_to_hls(red / 255.0, green / 255.0, blue / 255.0)
    hue = (hue * 360.0 + app_name_hue_shift(app_file)) % 360.0
    saturation = min(0.85, max(0.55, saturation))
    lightness = min(0.60, max(0.55, lightness)) + 0.06 * app_name_light_step(app_file)
    colour = _hls_hex(hue, lightness, saturation)
    for _ in range(25):
        if _contrast_ratio(_resolve_rgb(root, colour), _ART_CORNER_BG) >= 3.5:
            break
        lightness += 0.02
        colour = _hls_hex(hue, lightness, saturation)
    return colour


def _art_b64():
    return "".join(_ART_PNG_B64.split())


def _compose_art(dot_hex, dot_scale=1.0):
    """PIL: embedded artwork with an anti-aliased corner dot (128 px RGBA).

    dot_scale > 1 makes the dot (and its ring) larger, for the small icon sizes.
    """
    from PIL import ImageDraw
    art = Image.open(io.BytesIO(base64.b64decode(_art_b64()))).convert("RGBA")
    size, k = art.width, 4
    layer = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    r, ring = round(_DOT_RADIUS * dot_scale * k), round(_DOT_RING * dot_scale * k)
    # normal size: the standard position; larger dot: moved in so it still fits the corner
    c = _DOT_CENTRE * k if dot_scale <= 1.0 else size * k - (r + ring) - k
    draw.ellipse([c - r - ring, c - r - ring, c + r + ring, c + r + ring], fill=_ART_CORNER_BG + (255,))
    draw.ellipse([c - r, c - r, c + r, c + r], fill=tuple(_resolve_rgb(None, dot_hex)) + (255,))
    resampling = getattr(Image, "Resampling", Image)
    return Image.alpha_composite(art, layer.resize((size, size), resampling.LANCZOS))


def _icon_frame(dot_hex, size):
    """PIL: one icon size.  Small sizes get a bigger dot, sharpening and a light edge so the
    dark tile still reads on a dark taskbar."""
    from PIL import ImageDraw, ImageFilter
    small = size <= 32
    art = _compose_art(dot_hex, dot_scale=1.35 if small else 1.0)
    resampling = getattr(Image, "Resampling", Image)
    frame = art.resize((size, size), resampling.LANCZOS)
    if small:
        frame = frame.filter(ImageFilter.UnsharpMask(radius=0.6, percent=70, threshold=2))
    if size <= 48:
        ImageDraw.Draw(frame).rectangle([0, 0, size - 1, size - 1], outline=(214, 208, 228, 255))
    return frame


def _tk_art(master, dot_hex):
    """No-PIL fallback: the artwork as a Tk PhotoImage with a plain (non-AA) dot."""
    image = tk.PhotoImage(master=master, data=_art_b64())
    cx = cy = _DOT_CENTRE
    ring_colour = "#%02x%02x%02x" % _ART_CORNER_BG
    for radius, colour in ((_DOT_RADIUS + _DOT_RING, ring_colour), (_DOT_RADIUS, dot_hex)):
        for y in range(cy - radius, cy + radius + 1):
            half = int(math.sqrt(max(0, radius * radius - (y - cy) ** 2)))
            image.put(colour, to=(cx - half, y, cx + half + 1, y + 1))
    return image


def _square_from_generic(path):
    """PIL: centre-cropped square from splash.png/logo.png when it is roughly square, else None."""
    try:
        with Image.open(path) as source:
            image = source.convert("RGBA")
        width, height = image.size
        if not 0.75 <= width / float(height) <= 1.34:
            return None
        side = min(width, height)
        left, top = (width - side) // 2, (height - side) // 2
        return image.crop((left, top, left + side, top + side))
    except Exception:
        return None


def app_icon_frames(root, app_file, colors=None):
    """PIL: the fallback icon as [(size, RGBA image)].  Returns (frames, source, dot_colour).

    source is "art" (splash.png/logo.png from the application folder) or "embedded".
    """
    colors = colors or getattr(root, "_cc_theme_colors", None) or theme_palette_safe(root, DEFAULT_THEME)
    dot = app_identity_colour(root, colors, app_file)
    generic = app_generic_art_path(app_file)
    square = _square_from_generic(generic) if generic is not None else None
    resampling = getattr(Image, "Resampling", Image)
    if square is not None:
        return [(s, square.resize((s, s), resampling.LANCZOS)) for s in ICON_SIZES], "art", dot
    return [(s, _icon_frame(dot, s)) for s in ICON_SIZES], "embedded", dot


def app_icon_images(root, app_file, colors=None):
    """Build the fallback icon as Tk images.  Returns (images, source, dot_colour)."""
    if Image is not None and ImageTk is not None:
        frames, label, dot = app_icon_frames(root, app_file, colors)
        return [ImageTk.PhotoImage(frame, master=root) for _size, frame in frames], label, dot
    colors = colors or getattr(root, "_cc_theme_colors", None) or theme_palette_safe(root, DEFAULT_THEME)
    dot = app_identity_colour(root, colors, app_file)
    generic = app_generic_art_path(app_file)
    base, label = None, "embedded"
    if generic is not None:
        try:
            candidate = tk.PhotoImage(master=root, file=str(generic))
            if 0.75 <= candidate.width() / float(max(1, candidate.height())) <= 1.34:
                base, label = candidate, "art"
        except Exception:
            base = None
    if base is None:
        base = _tk_art(root, dot)
    images = []
    for target in (128, 64, 32, 16):
        factor = base.width() // target
        if factor >= 1:
            images.append(base.subsample(factor) if factor > 1 else base)
    return images or [base], label, dot


def _ico_bytes(frames):
    """Build a classic multi-size .ico (32-bit BMP entries with alpha) from PIL frames."""
    import struct
    entries, blobs = [], []
    offset = 6 + 16 * len(frames)
    for image in frames:
        width, height = image.size
        pixels = image.convert("RGBA").tobytes("raw", "BGRA")
        rows = [pixels[y * width * 4:(y + 1) * width * 4] for y in range(height - 1, -1, -1)]   # bottom-up
        mask_row = b"\x00" * (((width + 31) // 32) * 4)
        header = struct.pack("<IiiHHIIiiII", 40, width, height * 2, 1, 32, 0,
                             width * height * 4 + len(mask_row) * height, 0, 0, 0, 0)
        blob = header + b"".join(rows) + mask_row * height
        entries.append(struct.pack("<BBBBHHII", width % 256, height % 256, 0, 0, 1, 32, len(blob), offset))
        blobs.append(blob)
        offset += len(blob)
    return struct.pack("<HHH", 0, 1, len(frames)) + b"".join(entries) + b"".join(blobs)


def _write_icon_file(frames, app_file, dot):
    """Write the fallback icon as a real .ico (cached; the name carries the dot colour)."""
    base = Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir()) / "mrBmulti" / "cc_icons"
    base.mkdir(parents=True, exist_ok=True)
    stem = re.sub(r"[^A-Za-z0-9_.\-]", "_", Path(app_file).stem)
    path = base / f"{stem}_{dot.lstrip('#')}.ico"
    if not path.is_file() or path.stat().st_size < 1000:
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes(_ico_bytes([frame for _size, frame in frames]))
        tmp.replace(path)
    for old in base.glob(f"{stem}_*.ico"):             # keep only the current colour
        if old != path:
            try:
                old.unlink()
            except Exception:
                pass
    return path


def apply_fallback_icon(root, app_file, colors=None):
    """Apply the fallback icon to the window's toplevel.  True when applied.

    On Windows (with Pillow) the icon is written as a real multi-size .ico and applied
    with iconbitmap, the same path a real <app>.ico takes, which is the one Windows
    handles best for the title bar, taskbar and Alt-Tab.  Anywhere else, or if that
    fails, it is applied with iconphoto.  CC_ICON_FILE=0 forces iconphoto.

    A real .ico that was already applied is never replaced.  Calling again with new
    theme colours redraws the dot.
    """
    try:
        top = root.winfo_toplevel()
        if getattr(top, "_cc_icon_state", None) == "real":
            return False
        if _is_windows() and Image is not None and not _env_off("CC_ICON_FILE"):
            try:
                frames, label, dot = app_icon_frames(top, app_file, colors)
                icon_file = _write_icon_file(frames, app_file, dot)
                top.iconbitmap(default=str(icon_file))
                top._cc_icon_state = "fallback"
                top._cc_icon_info = {"source": label, "dot": dot, "via": "ico", "file": str(icon_file)}
                return True
            except Exception:
                pass                                   # fall back to iconphoto below
        images, label, dot = app_icon_images(top, app_file, colors)
        top.iconphoto(True, *images)
        top._cc_icon_images = images            # keep references or the icon vanishes
        top._cc_icon_state = "fallback"
        top._cc_icon_info = {"source": label, "dot": dot, "via": "photo"}
        return True
    except Exception:
        return False


def _remember_theme_and_icon(root, colors):
    """Called by apply_theme: remember the colours, and give the app an icon if it has none."""
    try:
        top = root.winfo_toplevel()
        if not isinstance(top, tk.Tk):
            return
        top._cc_theme_colors = dict(colors)
        if _env_off("CC_ICON"):
            return
        state = getattr(top, "_cc_icon_state", None)
        if state == "real":
            return
        main = main_app_file()
        if main is None:
            return
        if state is None:
            apply_app_icon(top, main)           # a real <app>.ico wins, otherwise the fallback
        else:
            apply_fallback_icon(top, main, colors)   # theme changed: redraw the dot
    except Exception:
        pass


# ── generated splash ──────────────────────────────────────────────────────────
def _startup_settings():
    config = layered_config()
    startup = config.get("startup") if isinstance(config.get("startup"), dict) else {}

    def number(key, default):
        for source in (startup, config):
            try:
                if key in source:
                    return int(source[key])
            except Exception:
                pass
        return default

    auto = startup.get("splash_auto", config.get("splash_auto", True))
    return {
        "min_ms": number("splash_duration_ms", APP_SPLASH_MIN_MS),
        "timeout_ms": number("splash_timeout_ms", APP_SPLASH_TIMEOUT_MS),
        "height": number("splash_height", APP_SPLASH_HEIGHT),
        "auto": auto is not False,
        "theme": str(config.get("ui_theme_name") or DEFAULT_THEME),
    }


def _draw_generated_splash(splash, app_file, height):
    """Draw the generated splash on `splash`; returns (width, height)."""
    import tkinter.font as tkfont
    h = max(120, int(height))
    w = round(h * 1.6)
    scale = h / 400.0
    colors = theme_palette_safe(splash, normalize_theme_name(_startup_settings()["theme"]))
    dot = app_identity_colour(splash, colors, app_file)

    canvas = tk.Canvas(splash, width=w, height=h, bg=colors["bg"], highlightthickness=0, bd=0)
    canvas.pack()
    canvas.create_rectangle(1, 1, w - 1, h - 1, outline=colors["border"], width=2)
    corner = round(h * 0.26)
    canvas.create_polygon(w - 1, h - corner, w - 1, h - 1, w - corner, h - 1, fill=dot, outline="")

    art_px = round(h * 0.58)
    pad = round(h * 0.09)
    if Image is not None and ImageTk is not None:
        resampling = getattr(Image, "Resampling", Image)
        photo = ImageTk.PhotoImage(_compose_art(dot).resize((art_px, art_px), resampling.LANCZOS), master=splash)
    else:
        photo = _tk_art(splash, dot)
        if art_px >= 192:
            photo = photo.zoom(2)
        elif art_px <= 80:
            photo = photo.subsample(2)
    canvas.create_image(pad, h // 2, image=photo, anchor="w")
    splash._app_splash_image = photo

    text_x = pad + art_px + round(h * 0.07)
    room = w - text_x - pad
    name = app_display_name(app_file)
    size = max(12, round(36 * scale))
    floor = max(14, round(26 * scale))          # shrink to a readable size, then wrap
    font = tkfont.Font(root=splash, family="Segoe UI", size=-size, weight="bold")
    while size > floor and font.measure(name) > room:
        size -= 2
        font.configure(size=-size)
    canvas.create_text(text_x, h // 2 - round(8 * scale), text=name, anchor="sw", font=font,
                       fill=colors["fg"], width=room)
    line_y = h // 2 + round(8 * scale)
    canvas.create_rectangle(text_x, line_y, text_x + round(110 * scale), line_y + max(2, round(4 * scale)),
                            fill=dot, outline="")
    small = tkfont.Font(root=splash, family="Segoe UI", size=-max(9, round(15 * scale)))
    canvas.create_text(text_x, line_y + round(26 * scale), text="Starting\u2026", anchor="w",
                       font=small, fill=colors["muted"])
    return w, h


def auto_splash():
    """Start the splash when the application did not ask for one.  Returns the Popen or None.

    Called when this module is first imported.  Does nothing for tools, tests, frozen
    builds, a second call, apps with a <app>.nosplash file, CC_SPLASH=0, or when
    ui_choices_global.json or the app's own <app>.json turns it off
    (startup.splash_auto=false or a duration of 0).
    """
    try:
        if _env_off("CC_SPLASH") or "--splash" in sys.argv:
            return None
        if getattr(builtins, "_cc_splash_launched", False):
            return getattr(builtins, "_cc_splash_process", None)
        main = main_app_file()
        if main is None or main == Path(__file__).resolve():
            return None
        if main.with_suffix(".nosplash").exists():
            return None
        if (os.name != "nt" and sys.platform != "darwin"
                and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY")):
            return None
        settings = _startup_settings()
        if not settings["auto"] or settings["min_ms"] <= 0:
            return None
        return launch_app_splash(
            str(main), min_ms=settings["min_ms"],
            timeout_ms=max(settings["timeout_ms"], settings["min_ms"]), height=settings["height"],
        )
    except Exception:
        return None


set_app_identity()
auto_splash()


if __name__ == "__main__":
    # Internal entry point used by launch_app_splash(): splash process only.
    if len(sys.argv) >= 7 and sys.argv[1] == "--splash":
        run_splash_process(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]))
    else:
        # Standalone instructional window; original splash subprocess is unchanged.
        from cpc_helper_guide import launch as _launch_helper_guide
        _launch_helper_guide("theme", sys.modules["__main__"], __file__)