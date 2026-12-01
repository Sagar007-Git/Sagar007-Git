#!/usr/bin/env python3
"""
Builds the terminal card for the profile README.

Edit CONFIG below, then run from the repo root:

    python3 tools/make_card.py

It writes assets/card-dark.svg and assets/card-light.svg.
Standard library only. Nothing to install.
"""

from html import escape
from pathlib import Path
import random

# ---------------------------------------------------------------- edit me --
CONFIG = {
    "user": "sagar",          # left side of the prompt: you@devorg
    "host": "devorg",
    "name": "Sagar Patil",
    "rows": [
        ("Role",             "Salesforce Developer"),
        ("Stack",            "Apex, LWC, SOQL, Flow"),
        ("Off-Platform",     "Java, Spring Boot, Django, JS"),
        ("Tooling",          "sf cli, VS Code, Git"),
        ("Focus",            "LWC apps backed by Apex"),
        ("Uptime",           "in production since Feb 2026"),
        ("Governor Limits",  "respected"),
        ("Connected Status", "Connected, open to ideas"),
    ],
    "command": "sf org display --target-org me",
    "animate": True,        # one load sequence + blinking cursor
}
# ---------------------------------------------------------------------------

THEMES = {
    "dark": {
        "window": "#161b22", "border": "#30363d", "divider": "#21262d",
        "fg": "#e6edf3", "muted": "#7d8590", "accent": "#4aa8ff",
        "dots": "#30363d",
        "cells": ["#21262d", "#1a4b7a", "#2167ad", "#3a8fe0", "#79c0ff"],
    },
    "light": {
        "window": "#ffffff", "border": "#d0d7de", "divider": "#eaeef2",
        "fg": "#1f2328", "muted": "#656d76", "accent": "#0176d3",
        "dots": "#d0d7de",
        "cells": ["#eff2f5", "#b6d8fb", "#74b3f2", "#2f86dd", "#0b5cad"],
    },
}

# A cloud drawn on a contribution-style grid. '#' = lit cell.
CLOUD = [
    "................",
    "................",
    "......####......",
    ".....######.....",
    "..##.#######.#..",
    ".####.######.##.",
    ".##############.",
    ".##############.",
    "..############..",
    "................",
]

FONT = ("ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, "
        "'Liberation Mono', monospace")

W, PAD = 860, 28
CELL, GAP = 14, 4
PITCH = CELL + GAP


def build(theme_name: str, cfg: dict) -> str:
    t = THEMES[theme_name]
    rnd = random.Random(42)  # same "contributions" every build
    anim = cfg["animate"]

    line_h = 24
    head_y = 122
    rows_y0 = head_y + 32
    last_row_y = rows_y0 + (len(cfg["rows"]) - 1) * line_h
    grid_h = len(CLOUD) * PITCH - GAP
    # center the grid against the text block beside it
    grid_x = PAD
    grid_y = round(((head_y - 14) + (last_row_y + 4)) / 2 - grid_h / 2)
    col_x = grid_x + len(CLOUD[0]) * PITCH + 44
    val_x = col_x + 160
    prompt2_y = max(grid_y + len(CLOUD) * PITCH, last_row_y) + 44
    H = prompt2_y + 30

    def delay(ms):
        return f' style="animation-delay:{ms}ms"' if anim else ""

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="{escape(cfg["name"])}, {escape(cfg["rows"][0][1])}">'
    )
    out.append(f"<title>{escape(cfg['name'])}</title>")
    out.append("<style>")
    out.append(f"text{{font-family:{FONT};font-size:14px;fill:{t['fg']}}}")
    out.append(f".m{{fill:{t['muted']}}} .a{{fill:{t['accent']}}} "
               f".b{{font-weight:700}} .s{{font-size:12px}}")
    if anim:
        out.append("@keyframes in{from{opacity:0}}"
                   "@keyframes blink{50%{opacity:0}}"
                   ".f{animation:in .4s ease-out backwards}"
                   ".cur{animation:in .1s backwards 1500ms,"
                   "blink 1.1s steps(1) 1600ms infinite}"
                   "@media (prefers-reduced-motion:reduce){"
                   ".f,.cur{animation:none}}")
    out.append("</style>")

    # window
    out.append(f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" '
               f'fill="{t["window"]}" stroke="{t["border"]}"/>')
    for i in range(3):
        out.append(f'<circle cx="{22 + i*18}" cy="20" r="5.5" '
                   f'fill="{t["dots"]}"/>')
    out.append(f'<text x="{W/2}" y="24" text-anchor="middle" class="m s">'
               f'{escape(cfg["user"])}@{escape(cfg["host"])}: ~</text>')
    out.append(f'<line x1="1" y1="40" x2="{W-1}" y2="40" '
               f'stroke="{t["divider"]}"/>')

    # first prompt
    out.append(f'<text x="{PAD}" y="76"><tspan class="m">~ </tspan>'
               f'<tspan class="a">\u276f</tspan> '
               f'{escape(cfg["command"])}</text>')

    # cloud grid, lit column by column
    for r, line in enumerate(CLOUD):
        for c, ch in enumerate(line):
            lvl = rnd.choice([1, 2, 2, 2, 3, 3, 3, 4]) if ch == "#" else 0
            x, y = grid_x + c * PITCH, grid_y + r * PITCH
            if lvl:  # empty cell underneath, so lit cells "light up"
                out.append(f'<rect x="{x}" y="{y}" width="{CELL}" '
                           f'height="{CELL}" rx="3" fill="{t["cells"][0]}"/>')
            cls = ' class="f"' if (anim and lvl) else ""
            d = delay(250 + c * 35) if lvl else ""
            out.append(f'<rect x="{x}" y="{y}" width="{CELL}" '
                       f'height="{CELL}" rx="3" fill="{t["cells"][lvl]}"'
                       f'{cls}{d}/>')

    # heading + rows, printed one line at a time
    cls = ' class="b f"' if anim else ' class="b"'
    out.append(f'<text x="{col_x}" y="{head_y}"{cls}{delay(300)}>'
               f'<tspan class="m">=== </tspan>{escape(cfg["name"])}</text>')
    for i, (k, v) in enumerate(cfg["rows"]):
        y = rows_y0 + i * line_h
        g = ' class="f"' if anim else ""
        out.append(f'<g{g}{delay(420 + i*110)}>'
                   f'<text x="{col_x}" y="{y}" class="a">{escape(k)}</text>'
                   f'<text x="{val_x}" y="{y}">{escape(v)}</text></g>')

    # second prompt + cursor
    g = ' class="f"' if anim else ""
    out.append(f'<g{g}{delay(1400)}>'
               f'<text x="{PAD}" y="{prompt2_y}"><tspan class="m">~ </tspan>'
               f'<tspan class="a">\u276f</tspan></text></g>')
    cur = ' class="cur"' if anim else ""
    out.append(f'<rect x="{PAD + 30}" y="{prompt2_y - 13}" width="8" '
               f'height="16" fill="{t["fg"]}"{cur}/>')

    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    (root / "assets").mkdir(exist_ok=True)
    for name in THEMES:
        path = root / "assets" / f"card-{name}.svg"
        path.write_text(build(name, CONFIG), encoding="utf-8")
        print(f"wrote {path.relative_to(root)}")
