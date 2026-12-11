#!/usr/bin/env python3
"""Rende le immagini di condivisione (Open Graph) da scripts/og/og.html con Chrome headless.

    python3 scripts/og.py   ->   assets/brand/og-it.jpg, assets/brand/og-en.jpg  (1200x630)

Serve rifarle solo se cambiano ritratto, testi o logo: i numeri non sono nell'immagine.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "scripts" / "og" / "og.html"
OUT = ROOT / "assets" / "brand"


def chrome():
    for name in ("google-chrome", "chromium", "chromium-browser"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("Chrome non trovato")


def main():
    exe = chrome()
    with tempfile.TemporaryDirectory() as tmp:
        for lang in ("it", "en"):
            png = pathlib.Path(tmp) / f"og-{lang}.png"
            subprocess.run([
                exe, "--headless=old", "--disable-gpu", "--hide-scrollbars",
                "--force-device-scale-factor=1", "--window-size=1200,630",
                "--virtual-time-budget=8000", "--allow-file-access-from-files",
                f"--user-data-dir={tmp}/profile", f"--screenshot={png}",
                f"{SRC.as_uri()}?lang={lang}",
            ], check=True, capture_output=True)
            out = OUT / f"og-{lang}.jpg"
            subprocess.run(["convert", str(png), "-strip", "-quality", "86",
                            "-sampling-factor", "4:2:0", str(out)], check=True)
            print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
