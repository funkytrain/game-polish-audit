#!/usr/bin/env python3
"""Helpers to look at (and measure) what a game shows and plays. Needs Pillow and NumPy;
frames and loudness need ffmpeg on the PATH.

  python look.py sheet OUT.jpg IMG [IMG ...] [--cols 3] [--width 640]
      one labelled contact sheet, to compare screens side by side
  python look.py cvd OUT_DIR IMG [IMG ...]
      the same images as seen with deuteranopia, protanopia and tritanopia
  python look.py frames VIDEO OUT_DIR [--every 1.0] [--start 0] [--length 0]
      still frames of a recording
  python look.py loudness FILE_OR_DIR [...]
      integrated loudness (LUFS) and true peak of audio files, loudest first

Writes only to the output paths given.
"""
import argparse
import glob
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

# Machado, Oliveira and Fernandes (2009), severity 1.0, applied to linear RGB.
CVD = {
    "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "tritanopia": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}
AUDIO = (".wav", ".ogg", ".mp3", ".flac")


def expand(paths):
    out = []
    for p in paths:
        out += sorted(glob.glob(p)) if any(c in p for c in "*?") else [p]
    return out


def sheet(a):
    from PIL import Image, ImageDraw, ImageFont
    imgs = expand(a.images)
    font = ImageFont.load_default(18)
    tiles = []
    for p in imgs:
        im = Image.open(p).convert("RGB")
        im = im.resize((a.width, round(im.height * a.width / im.width)), Image.LANCZOS)
        tile = Image.new("RGB", (a.width, im.height + 26), "white")
        tile.paste(im, (0, 26))
        ImageDraw.Draw(tile).text((6, 3), os.path.splitext(os.path.basename(p))[0], fill="black", font=font)
        tiles.append(tile)
    cols = min(a.cols, len(tiles))
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    heights = [max(t.height for t in r) for r in rows]
    out = Image.new("RGB", (cols * a.width, sum(heights)), "white")
    y = 0
    for r, h in zip(rows, heights):
        for x, t in enumerate(r):
            out.paste(t, (x * a.width, y))
        y += h
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    out.save(a.out, quality=90)
    print(f"{a.out}: {len(tiles)} images, {out.width}x{out.height}")


def cvd(a):
    import numpy as np
    from PIL import Image
    os.makedirs(a.out, exist_ok=True)
    for p in expand(a.images):
        c = np.asarray(Image.open(p).convert("RGB"), dtype=np.float64) / 255.0
        lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        for name, m in CVD.items():
            v = np.clip(lin @ np.array(m).T, 0.0, 1.0)
            v = np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)
            dst = os.path.join(a.out, f"{os.path.splitext(os.path.basename(p))[0]}_{name}.png")
            Image.fromarray((v * 255 + 0.5).astype("uint8")).save(dst)
            print(dst)


def frames(a):
    os.makedirs(a.out, exist_ok=True)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(a.start), "-i", a.video]
    if a.length > 0:
        cmd += ["-t", str(a.length)]
    cmd += ["-vf", f"fps=1/{a.every}", "-q:v", "3", os.path.join(a.out, "frame_%04d.jpg")]
    subprocess.run(cmd, check=True)
    print(f"{len(glob.glob(os.path.join(glob.escape(a.out), 'frame_*.jpg')))} frames in {a.out}")


def loudness(a):
    files = []
    for p in expand(a.paths):
        if os.path.isdir(p):
            files += [os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs if f.lower().endswith(AUDIO)]
        elif os.path.exists(p):
            files.append(p)
        else:
            print("not found:", p)

    def measure(p):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", p, "-af", "ebur128=peak=true", "-f", "null", "-"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        tail = r.stderr[r.stderr.rfind("Summary:"):]
        lufs, peak = re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", tail), re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", tail)
        return p, float(lufs.group(1)) if lufs and lufs.group(1) not in ("-inf", "-70.0") else None, float(peak.group(1)) if peak else None

    with ThreadPoolExecutor(max(1, min(8, (os.cpu_count() or 2) // 2))) as ex:
        rows = list(ex.map(measure, files))
    print("LUFS    peak dBFS  file   (sounds under 0.4 s have no reliable LUFS: compare their peaks)")
    for p, l, k in sorted(rows, key=lambda r: -(r[1] if r[1] is not None else -999)):
        fmt = lambda v: "   n/a" if v is None else f"{v:6.1f}"
        print(f"{fmt(l)}  {fmt(k)}     {p}")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(required=True)
    p = sub.add_parser("sheet"); p.add_argument("out"); p.add_argument("images", nargs="+")
    p.add_argument("--cols", type=int, default=3); p.add_argument("--width", type=int, default=640); p.set_defaults(run=sheet)
    p = sub.add_parser("cvd"); p.add_argument("out"); p.add_argument("images", nargs="+"); p.set_defaults(run=cvd)
    p = sub.add_parser("frames"); p.add_argument("video"); p.add_argument("out")
    for name, default in (("--every", 1.0), ("--start", 0.0), ("--length", 0.0)):
        p.add_argument(name, type=float, default=default)
    p.set_defaults(run=frames)
    p = sub.add_parser("loudness"); p.add_argument("paths", nargs="+"); p.set_defaults(run=loudness)
    a = ap.parse_args()
    a.run(a)


if __name__ == "__main__":
    main()
