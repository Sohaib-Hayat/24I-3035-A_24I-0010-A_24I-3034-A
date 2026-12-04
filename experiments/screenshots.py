#!/usr/bin/env python3
"""Runs real CLI commands of the engine and saves their console output as
terminal-style PNG images (results/screenshots/). The text in every image is the
unedited output of the command shown in its title bar (long outputs are cut to the
lines listed in SHOTS)."""
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", r"C:\Windows\Fonts\consola.ttf",
         "/System/Library/Fonts/Menlo.ttc"]
FONT = next((f for f in FONTS if os.path.exists(f)), None)
TMP = os.path.join(".cache", "shot_campaign")  # relative: the commands run in ROOT

# Cases from the seed-35 selection of master_release_v1 (python run.py info):
# trap 47 = 7-47, trap 48 = 4-48, trap 49 = 2-49, first tier-L sample case = 1-40.
# (file name, command, first line, last line (exclusive) of the output to show)
SHOTS = [
    ("01_info", ["run.py", "info"], 0, 40),
    ("02_module_A_case47", ["run.py", "module", "A", "--case", "7-47"], 0, 40),
    ("03_module_B_case48", ["run.py", "module", "B", "--case", "4-48"], 0, 40),
    ("04_module_E_case49", ["run.py", "module", "E", "--case", "2-49"], 0, 40),
    ("05_module_H_case40", ["run.py", "module", "H", "--case", "1-40"], 0, 40),
    ("06_campaign_case40_days1to3", ["run.py", "campaign", "--case", "1-40", "--out", TMP], 0, 36),
    ("07_campaign_case40_summary", ["run.py", "campaign", "--case", "1-40", "--out", TMP], 78, 110),
    ("08_invalid_case", ["run.py", "module", "A", "--case", "99-99"], 0, 10),
    ("09_tests", ["-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], 0, 10),
]


def render(title, lines, path, width_chars=150):
    font = ImageFont.truetype(FONT, 15) if FONT else ImageFont.load_default()
    bbox = font.getbbox("M")
    cw = bbox[2] - bbox[0]
    ch = 20
    lines = [l[:width_chars] for l in lines]
    W = 24 + cw * max(60, min(width_chars, max((len(l) for l in lines), default=60)))
    H = 44 + ch * len(lines) + 16
    img = Image.new("RGB", (W, H), (30, 32, 38))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 30], fill=(58, 60, 68))
    for i, c in enumerate([(237, 106, 94), (245, 191, 79), (98, 197, 84)]):
        d.ellipse([12 + 20 * i, 9, 24 + 20 * i, 21], fill=c)
    d.text((80, 7), title, font=font, fill=(220, 220, 220))
    y = 40
    for l in lines:
        col = (215, 218, 224)
        if "FAIL" in l or "UNREACHABLE" in l or "unknown case" in l:
            col = (240, 130, 120)
        elif l.startswith("Day ") or l.startswith("Module ") or l.startswith("SUMMARY") or "passed" in l:
            col = (130, 200, 255)
        d.text((12, y), l, font=font, fill=col)
        y += ch
    img.save(path)


def main():
    out = os.path.join(ROOT, "results", "screenshots")
    os.makedirs(out, exist_ok=True)
    for name, cmd, a, b in SHOTS:
        p = subprocess.run([sys.executable] + cmd, cwd=ROOT, capture_output=True, text=True)
        text = (p.stdout + p.stderr).splitlines()
        title = "$ python " + " ".join(cmd) + ("   (lines %d-%d of %d)" % (a + 1, min(b, len(text)), len(text)) if len(text) > b - a else "")
        render(title, text[a:b], os.path.join(out, name + ".png"))
        with open(os.path.join(out, name + ".txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(text) + "\n")
        print("saved", name, "exit", p.returncode)


if __name__ == "__main__":
    main()
