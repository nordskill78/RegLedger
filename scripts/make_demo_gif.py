#!/usr/bin/env python3
"""Not part of the toolkit; needs Pillow (`pip install pillow`); regenerates
docs/demo.gif from live tool output.

Builds docs/demo.gif — an animated "terminal session" for the README, made
from the REAL output of the RegLedger tools (tools/*.py). The text in the
frames is exactly what the tools print right now; the script does not
invent anything and does not touch tools/ or data/.

Run (safe to re-run any time, e.g. after the tools' wording changes):
    python scripts/make_demo_gif.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import textwrap
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow is not installed. Install it: pip install pillow", file=sys.stderr)
    sys.exit(1)

REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = REPO_ROOT / "docs" / "demo.gif"

# ---- "terminal" geometry and colors -----------------------------------
WIDTH, HEIGHT = 960, 540
MARGIN_X, MARGIN_Y = 16, 14
FONT_SIZE = 15
LINE_H = 20
BG = (18, 18, 20)
FG = (223, 223, 223)
PROMPT_COLOR = (98, 209, 150)
DIM = (130, 130, 132)
PALETTE_COLORS = 64

FONT_CANDIDATES = [
    r"C:\Windows\Fonts\consola.ttf",
    r"C:\Windows\Fonts\CascadiaMono.ttf",
    r"C:\Windows\Fonts\CascadiaMonoRegular.ttf",
    r"C:\Windows\Fonts\DejaVuSansMono.ttf",
]

PROMPT_PREFIX = "$ "

# emoji the terminal's monospace font can't render — swapped for ASCII
EMOJI_MAP = {
    "\u2705": "[OK]",       # ✅
    "\u26a0\ufe0f": "[!]",  # ⚠️
    "\u26a0": "[!]",        # ⚠
    "\u26d4": "[X]",        # ⛔
    "\u2b50\u2b50": "[**]", # ⭐⭐
    "\u2b50": "[*]",        # ⭐
    "\ufe0f": "",           # lone variation selector
}

# (command, how many output lines to take, from where: "head"/"tail"/"all")
COMMANDS: list[tuple[list[str], int | None, str]] = [
    (["python", "tools/coverage.py", "--summary"], 14, "head"),
    (
        ["python", "tools/jurisdiction.py", "--recognize", "--iban", "DE89370400440532013000"],
        None,
        "all",
    ),
    (["python", "tools/playbook.py", "--controls", "NL"], 10, "head"),
    (["python", "tools/sanctions.py", "--selftest"], 4, "tail"),
]


def load_font() -> ImageFont.FreeTypeFont:
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, FONT_SIZE)
            except OSError:
                continue
    print("No monospace TTF found in C:\\Windows\\Fonts — falling back to default().", file=sys.stderr)
    return ImageFont.load_default()


def clean_text(text: str) -> str:
    for bad, good in EMOJI_MAP.items():
        text = text.replace(bad, good)
    return text


def run_tool(argv: list[str]) -> list[str]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    proc = subprocess.run(
        argv,
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    return clean_text(out).splitlines()


def select_lines(lines: list[str], limit: int | None, mode: str) -> list[str]:
    if not limit:
        return lines
    if mode == "head":
        return lines[:limit]
    if mode == "tail":
        return lines[-limit:]
    return lines


def wrap_to_width(line: str, max_chars: int) -> list[str]:
    """Wraps a line to the terminal width. Short lines (including tables
    aligned with spaces) are returned as-is — we don't touch whitespace,
    so as not to break the columns. Long ones are wrapped on word
    boundaries."""
    if len(line) <= max_chars:
        return [line]
    wrapped = textwrap.wrap(
        line,
        width=max_chars,
        break_long_words=True,
        break_on_hyphens=False,
    )
    return wrapped or [""]


def char_width(draw: ImageDraw.ImageDraw, font: ImageFont.FreeTypeFont) -> float:
    sample = "M" * 20
    return draw.textlength(sample, font=font) / 20


class Terminal:
    """Accumulates the "session" lines and draws frames — only the bottom
    part of the buffer is visible, as in a real scrolling terminal."""

    def __init__(self, font: ImageFont.FreeTypeFont, max_chars: int):
        self.font = font
        self.max_chars = max_chars
        self.lines: list[tuple[str, tuple[int, int, int]]] = []
        self.rows_visible = (HEIGHT - 2 * MARGIN_Y) // LINE_H
        self.frames: list[tuple[Image.Image, int]] = []

    def _snapshot(self, duration_ms: int) -> None:
        img = Image.new("RGB", (WIDTH, HEIGHT), BG)
        draw = ImageDraw.Draw(img)
        visible = self.lines[-self.rows_visible :]
        y = MARGIN_Y
        for text, color in visible:
            draw.text((MARGIN_X, y), text, font=self.font, fill=color)
            y += LINE_H
        self.frames.append((img, duration_ms))

    def type_command(self, command_text: str) -> None:
        full = PROMPT_PREFIX + command_text
        self.lines.append(("", PROMPT_COLOR))
        idx = len(self.lines) - 1
        step = 2
        for n in range(step, len(full) + step, step):
            shown = full[:n]
            self.lines[idx] = (shown, PROMPT_COLOR)
            self._snapshot(45)
        self.lines[idx] = (full, PROMPT_COLOR)
        self._snapshot(650)  # short pause before "execution"

    def print_output(self, raw_lines: list[str], hold_ms: int) -> None:
        for raw in raw_lines:
            for wrapped in wrap_to_width(raw, self.max_chars):
                self.lines.append((wrapped, FG))
        self.lines.append(("", FG))
        self._snapshot(hold_ms)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        base = self.frames[0][0].quantize(colors=PALETTE_COLORS, dither=Image.NONE)
        quantized = [base] + [
            f.quantize(colors=PALETTE_COLORS, palette=base, dither=Image.NONE)
            for f, _ in self.frames[1:]
        ]
        durations = [d for _, d in self.frames]
        quantized[0].save(
            path,
            save_all=True,
            append_images=quantized[1:],
            duration=durations,
            loop=0,
            optimize=True,
            disposal=2,
        )


def main() -> None:
    font = load_font()
    probe_img = Image.new("RGB", (10, 10))
    probe_draw = ImageDraw.Draw(probe_img)
    cw = char_width(probe_draw, font)
    max_chars = max(20, int((WIDTH - 2 * MARGIN_X) / cw))

    term = Terminal(font, max_chars)

    for argv, limit, mode in COMMANDS:
        raw = run_tool(argv)
        shown = select_lines(raw, limit, mode)
        term.type_command(" ".join(argv))
        term.print_output(shown, hold_ms=2600)

    term.save(OUT_PATH)

    size_kb = OUT_PATH.stat().st_size / 1024
    total_ms = sum(d for _, d in term.frames)
    print(
        f"docs/demo.gif: {size_kb:.0f} KB, {len(term.frames)} frames, "
        f"{total_ms / 1000:.1f} s"
    )


if __name__ == "__main__":
    main()
