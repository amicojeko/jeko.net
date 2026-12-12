#!/usr/bin/env python3
"""Prepara le foto del media kit a partire dagli originali in _sorgenti/foto/ (fuori da git).

Per ogni foto crea in assets/photos/:
  <id>-1600.jpg  versione web grande (lato lungo 1600 px)
  <id>-800.jpg   versione web piccola (lato lungo 800 px)
  <id>-thumb.jpg miniatura (lato lungo 600 px)
  press/<id>.jpg alta risoluzione per la stampa (risoluzione piena dell'originale)
e lo zip assets/photos/jeko-foto-stampa.zip con tutte le alta risoluzione.

Tutti i metadati EXIF (compresa la posizione GPS) vengono rimossi; l'orientamento viene applicato.
_data/photos.yml viene aggiornato conservando alt, didascalie, credito e i flag hero/about
già scritti a mano. Le foto tolte da _sorgenti/foto/ spariscono dal sito.

Uso: python3 scripts/photos.py
"""
import re
import sys
import zipfile
from pathlib import Path

import yaml
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_sorgenti" / "foto"
OUT = ROOT / "assets" / "photos"
DATA = ROOT / "_data" / "photos.yml"
EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".webp"}
SIZES = {"1600": 1600, "800": 800, "thumb": 600}
PRESS_MAX = None  # None = nessun ridimensionamento: per la stampa serve il massimo
DEFAULT_CREDIT = "Stefano Guglielmetti"


def slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "foto"


def save(im, path, long_edge, quality):
    im = im.copy()
    if long_edge:
        im.thumbnail((long_edge, long_edge), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, "JPEG", quality=quality, optimize=True, progressive=True)  # niente exif=
    return im.size


def main():
    files = sorted(p for p in SRC.glob("*") if p.suffix.lower() in EXT)
    if not files:
        sys.exit(f"Nessuna foto in {SRC.relative_to(ROOT)}/")
    old = {p["id"]: p for p in (yaml.safe_load(DATA.read_text()) or [])} if DATA.exists() else {}
    entries, keep = [], set()
    for f in files:
        pid = slug(f.stem)
        im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
        w, h = save(im, OUT / f"{pid}-1600.jpg", SIZES["1600"], 84)
        save(im, OUT / f"{pid}-800.jpg", SIZES["800"], 82)
        tw, th = save(im, OUT / f"{pid}-thumb.jpg", SIZES["thumb"], 80)
        hw, hh = save(im, OUT / "press" / f"{pid}.jpg", PRESS_MAX, 95)
        keep |= {f"{pid}-1600.jpg", f"{pid}-800.jpg", f"{pid}-thumb.jpg", f"press/{pid}.jpg"}
        prev = old.get(pid, {})
        entries.append({
            "id": pid,
            "source": f.name,
            "web": f"/assets/photos/{pid}-1600.jpg",
            "web_small": f"/assets/photos/{pid}-800.jpg",
            "thumb": f"/assets/photos/{pid}-thumb.jpg",
            "hires": f"/assets/photos/press/{pid}.jpg",
            "w": w, "h": h, "tw": tw, "th": th, "hires_w": hw, "hires_h": hh,
            "alt": prev.get("alt", {"it": "", "en": ""}),
            "caption": prev.get("caption", {"it": "", "en": ""}),
            "credit": prev.get("credit", DEFAULT_CREDIT),
            "hero": prev.get("hero", False),
            "about": prev.get("about", False),
        })
        print(f"ok  {f.name} → {pid} ({hw}×{hh})")
    # rimuove i file di foto non più presenti negli originali
    for p in list(OUT.glob("*.jpg")) + list((OUT / "press").glob("*.jpg")):
        rel = p.relative_to(OUT).as_posix()
        if rel not in keep:
            p.unlink()
            print(f"via {rel}")
    with zipfile.ZipFile(OUT / "jeko-foto-stampa.zip", "w", zipfile.ZIP_STORED) as z:
        for e in entries:
            z.write(ROOT / e["hires"].lstrip("/"), f"jeko-{e['id']}.jpg")
    header = "# Generato da scripts/photos.py a partire da _sorgenti/foto/.\n# Puoi modificare a mano alt, didascalie, credito e i flag hero/about: lo script li conserva.\n"
    DATA.write_text(header + yaml.safe_dump(entries, allow_unicode=True, sort_keys=False, width=1000))
    missing = [e["id"] for e in entries if not e["alt"]["it"]]
    if missing:
        print(f"\nDa completare in _data/photos.yml (alt/didascalie): {', '.join(missing)}")


if __name__ == "__main__":
    main()
