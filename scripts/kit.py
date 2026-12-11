#!/usr/bin/env python3
"""Dati del media kit.

Gli snapshot mensili in data/snapshots/AAAA-MM.json contengono SOLO numeri letti dalle
dashboard (Meta Business Suite, TikTok Studio, YouTube Studio, Google Analytics, Telegram).
Questo script non inventa niente: valida gli snapshot, calcola i derivati (engagement rate,
totali, variazioni sul mese precedente) e scrive _data/kit.json con i numeri già formattati
in italiano e in inglese, pronti per i template Jekyll.

Uso:
  python3 scripts/kit.py check data/snapshots/2026-12.json   # valida uno snapshot
  python3 scripts/kit.py contenuti data/snapshots/2026-12.json  # conta i contenuti di paginegiappe.it
  python3 scripts/kit.py build                                # rigenera _data/kit.json

Formato snapshot: vedi .claude/skills/aggiorna-media-kit/SKILL.md (sezione "Snapshot").
Un valore che la dashboard non mostra va lasciato null: non stimarlo mai.
"""
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOTS = ROOT / "data" / "snapshots"
OUT = ROOT / "_data" / "kit.json"
PG_LOCAL = ROOT.parent / "JapaneseCookbook" / "static" / "paginegiappe-knowledge.json"
PG_REMOTE = "https://paginegiappe.it/paginegiappe-knowledge.json"

# Campi attesi per piattaforma (tutti interi o null, salvo dove indicato).
FIELDS = {
    "instagram": ["followers", "reach", "views", "interactions", "accounts_engaged", "likes", "comments", "saves", "shares", "profile_visits"],
    "facebook": ["followers", "reach", "views", "interactions"],
    "tiktok": ["followers", "video_views", "profile_views", "likes", "comments", "shares"],
    "youtube": ["subscribers", "views", "watch_time_hours", "avg_view_duration_s", "impressions", "ctr_pct", "likes", "comments", "shares"],
    "website": ["active_users", "views", "sessions", "avg_engagement_time_s"],
    "telegram": ["subscribers"],
}
FLOAT_FIELDS = {"ctr_pct", "watch_time_hours"}
FOLLOWER_KEY = {"instagram": "followers", "facebook": "followers", "tiktok": "followers",
                "youtube": "subscribers", "telegram": "subscribers"}
ORDER = ["instagram", "tiktok", "youtube", "facebook", "telegram", "website"]
NAMES = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube", "facebook": "Facebook",
         "telegram": "Telegram", "website": "paginegiappe.it"}

MONTHS = {
    "it": ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto",
           "settembre", "ottobre", "novembre", "dicembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August",
           "September", "October", "November", "December"],
}
COUNTRIES = {
    "IT": ("Italia", "Italy"), "CH": ("Svizzera", "Switzerland"), "US": ("Stati Uniti", "United States"),
    "JP": ("Giappone", "Japan"), "DE": ("Germania", "Germany"), "FR": ("Francia", "France"),
    "ES": ("Spagna", "Spain"), "GB": ("Regno Unito", "United Kingdom"), "BR": ("Brasile", "Brazil"),
    "SM": ("San Marino", "San Marino"), "BE": ("Belgio", "Belgium"), "NL": ("Paesi Bassi", "Netherlands"),
    "AT": ("Austria", "Austria"), "AR": ("Argentina", "Argentina"), "PT": ("Portogallo", "Portugal"),
    "IE": ("Irlanda", "Ireland"), "CA": ("Canada", "Canada"), "AU": ("Australia", "Australia"),
    "AL": ("Albania", "Albania"), "RO": ("Romania", "Romania"), "PL": ("Polonia", "Poland"),
    "GR": ("Grecia", "Greece"), "MX": ("Messico", "Mexico"), "IN": ("India", "India"),
    "TR": ("Turchia", "Turkey"), "SE": ("Svezia", "Sweden"), "DK": ("Danimarca", "Denmark"),
    "NO": ("Norvegia", "Norway"), "LU": ("Lussemburgo", "Luxembourg"), "MT": ("Malta", "Malta"),
    "HR": ("Croazia", "Croatia"), "SI": ("Slovenia", "Slovenia"), "KR": ("Corea del Sud", "South Korea"),
    "CN": ("Cina", "China"), "TW": ("Taiwan", "Taiwan"), "PH": ("Filippine", "Philippines"),
}


# ---------- formattazione ----------

def _group(n, sep):
    s = f"{abs(int(round(n))):,}".replace(",", sep)
    return ("-" if n < 0 else "") + s


def fmt_num(n, lang):
    """12.400 → 12,4K (it) / 12.4K (en); sotto i 10.000 numero intero col separatore."""
    if n is None:
        return None
    dec = "," if lang == "it" else "."
    thou = "." if lang == "it" else ","
    a = abs(n)
    for size, suf in ((1_000_000, "M"), (1_000, "K")):
        if a >= size * 10 or (size == 1_000_000 and a >= size):
            v = n / size
            s = f"{v:.1f}" if abs(v) < 1000 else f"{v:.0f}"
            s = s.rstrip("0").rstrip(".") if "." in s else s
            return s.replace(".", dec) + suf
    return _group(n, thou)


def fmt_pct(p, lang, digits=1):
    if p is None:
        return None
    s = f"{p:.{digits}f}"
    if digits:
        s = s.rstrip("0").rstrip(".")
    return s.replace(".", "," if lang == "it" else ".") + "%"


def fmt_duration(seconds):
    if seconds is None:
        return None
    m, s = divmod(int(round(seconds)), 60)
    return f"{m}:{s:02d}"


def both(fn, v, **kw):
    return {"it": fn(v, "it", **kw), "en": fn(v, "en", **kw)}


def fmt_date(iso):
    d = date.fromisoformat(iso)
    return {"it": f"{d.day} {MONTHS['it'][d.month - 1]} {d.year}",
            "en": f"{d.day} {MONTHS['en'][d.month - 1]} {d.year}"}


# ---------- validazione ----------

def check(snap, path="snapshot"):
    errors, warnings = [], []
    for key in ("month", "captured_at", "window", "platforms"):
        if key not in snap:
            errors.append(f"manca '{key}'")
    w = snap.get("window", {})
    if w and not all(k in w for k in ("days", "start", "end")):
        errors.append("window deve avere days, start, end")
    for pid, data in snap.get("platforms", {}).items():
        if pid not in FIELDS:
            errors.append(f"piattaforma sconosciuta: {pid}")
            continue
        extra = sorted(set(data) - set(FIELDS[pid]) - {"source", "notes"})
        if extra:
            errors.append(f"{pid}: campi non previsti {extra} (il kit non aggiunge metriche nuove)")
        for f in FIELDS[pid]:
            if f not in data:
                warnings.append(f"{pid}.{f} assente (usa null se la dashboard non lo mostra)")
                continue
            v = data[f]
            if v is None:
                continue
            ok = isinstance(v, (int, float)) if f in FLOAT_FIELDS else isinstance(v, int)
            if not ok or v < 0:
                errors.append(f"{pid}.{f} = {v!r}: atteso numero {'decimale' if f in FLOAT_FIELDS else 'intero'} >= 0")
        if not data.get("source"):
            errors.append(f"{pid}.source mancante (da dove viene il dato?)")
    for pid, aud in snap.get("audience", {}).items():
        for part in ("age", "gender"):
            vals = aud.get(part) or {}
            tot = sum(v for v in vals.values() if v is not None)
            if vals and not 97 <= tot <= 103:
                warnings.append(f"audience.{pid}.{part}: le percentuali sommano {tot:.1f}")
        for c in aud.get("countries") or []:
            if c.get("code") not in COUNTRIES:
                warnings.append(f"audience.{pid}.countries: codice {c.get('code')} senza nome IT/EN in kit.py")
    for e in errors:
        print(f"ERRORE  {path}: {e}")
    for wmsg in warnings:
        print(f"avviso  {path}: {wmsg}")
    return not errors


# ---------- contenuti paginegiappe.it ----------

def pg_counts():
    if PG_LOCAL.exists():
        data, src = json.loads(PG_LOCAL.read_text()), str(PG_LOCAL)
    else:
        with urllib.request.urlopen(PG_REMOTE, timeout=30) as r:
            data, src = json.load(r), PG_REMOTE
    counts = {k: len(data.get(k, [])) for k in ("ricette", "ingredienti", "strumenti", "negozi", "negozi_online", "blog")}
    return {
        "recipes": counts["ricette"],
        "ingredient_guides": counts["ingredienti"],
        "tool_guides": counts["strumenti"],
        "shops": counts["negozi"] + counts["negozi_online"],
        "articles": counts["blog"],
        "since": 2020,
        "source": f"paginegiappe-knowledge.json ({data.get('meta', {}).get('generated', '?')[:10]})",
    }, src


# ---------- build ----------

def load_snapshots():
    files = sorted(p for p in SNAPSHOTS.glob("*.json") if not p.name.startswith("_"))
    return [(p, json.loads(p.read_text())) for p in files]


def engagement(pid, d):
    """Interazioni / (copertura o visualizzazioni) nella finestra. None se mancano i dati."""
    if pid in ("instagram", "facebook"):
        num, den, method = d.get("interactions"), d.get("reach"), "reach"
    elif pid == "tiktok":
        parts = [d.get(k) for k in ("likes", "comments", "shares")]
        num = sum(parts) if all(p is not None for p in parts) else None
        den, method = d.get("video_views"), "views"
    elif pid == "youtube":
        parts = [d.get(k) for k in ("likes", "comments", "shares")]
        num = sum(p for p in parts if p is not None) if parts[0] is not None else None
        den, method = d.get("views"), "views"
    else:
        return None
    if not num or not den:
        return None
    return {"value": round(num / den * 100, 2), "method": method, "fmt": both(fmt_pct, num / den * 100)}


def delta(cur, prev):
    if cur is None or not prev:
        return None
    pct = (cur - prev) / prev * 100
    if abs(pct) < 0.05:
        return None
    sign = "+" if pct >= 0 else "−"
    return {"value": round(pct, 1), "fmt": {l: sign + fmt_pct(abs(pct), l) for l in ("it", "en")}}


def stat(key, value, prev=None, kind="num"):
    if value is None:
        return None
    if kind == "dur":
        f = {"it": fmt_duration(value), "en": fmt_duration(value)}
    elif kind == "pct":
        f = both(fmt_pct, value)
    else:
        f = both(fmt_num, value)
    out = {"key": key, "value": value, "fmt": f}
    d = delta(value, prev) if prev is not None else None
    if d:
        out["delta"] = d
    return out


STATS = {  # (chiave i18n, campo, tipo) — mostrate in quest'ordine
    "instagram": [("views", "views", "num"), ("reach", "reach", "num"), ("interactions", "interactions", "num"), ("accounts_engaged", "accounts_engaged", "num"), ("profile_visits", "profile_visits", "num")],
    "facebook": [("reach", "reach", "num"), ("views", "views", "num"), ("interactions", "interactions", "num")],
    "tiktok": [("video_views", "video_views", "num"), ("profile_views", "profile_views", "num"), ("likes", "likes", "num")],
    "youtube": [("views", "views", "num"), ("watch_time_hours", "watch_time_hours", "num"), ("avg_view_duration", "avg_view_duration_s", "dur")],
    "website": [("views", "views", "num"), ("sessions", "sessions", "num"), ("avg_engagement_time", "avg_engagement_time_s", "dur")],
    "telegram": [],
}


def audience_block(aud):
    out = {}
    if aud.get("age"):
        top = max(aud["age"].values())
        out["age"] = [{"range": k, "pct": v, "fmt": both(fmt_pct, v, digits=0), "w": round(v / top * 100, 1)}
                      for k, v in aud["age"].items() if v is not None]
    if aud.get("gender"):
        out["gender"] = {k: {"pct": v, "fmt": both(fmt_pct, v, digits=0)} for k, v in aud["gender"].items() if v is not None}
    if aud.get("countries"):
        out["countries"] = [{"code": c["code"], "name": dict(zip(("it", "en"), COUNTRIES.get(c["code"], (c["code"], c["code"])))),
                             "pct": c["pct"], "fmt": both(fmt_pct, c["pct"])} for c in aud["countries"][:5]]
    if aud.get("cities"):
        out["cities"] = [{"name": c["name"], "pct": c.get("pct"), "fmt": both(fmt_pct, c["pct"]) if c.get("pct") is not None else None}
                         for c in aud["cities"][:5]]
    return out


def build():
    snaps = load_snapshots()
    if not snaps:
        sys.exit("Nessuno snapshot in data/snapshots/: lancia prima la skill aggiorna-media-kit.")
    for p, s in snaps:
        if not check(s, p.name):
            sys.exit(f"Snapshot non valido: {p.name}")
    _, cur = snaps[-1]
    prev = snaps[-2][1] if len(snaps) > 1 else {}
    pplat = prev.get("platforms", {})

    platforms, community, views_total = [], 0, 0
    for pid in ORDER:
        d = cur["platforms"].get(pid)
        if not d:
            continue
        fk = FOLLOWER_KEY.get(pid)
        headline = None
        if fk and d.get(fk) is not None:
            headline = stat(fk, d[fk], pplat.get(pid, {}).get(fk))
            community += d[fk]
        if pid == "website" and d.get("active_users") is not None:
            headline = stat("active_users", d["active_users"], pplat.get(pid, {}).get("active_users"))
        views = d.get("video_views") if pid == "tiktok" else d.get("views")
        if pid != "website" and views:
            views_total += views
        platforms.append({
            "id": pid, "name": NAMES[pid], "headline": headline,
            "stats": [s for s in (stat(k, d.get(f), pplat.get(pid, {}).get(f), kind) for k, f, kind in STATS[pid]) if s],
            "engagement": engagement(pid, d),
            "source": d.get("source"),
        })

    aud = cur.get("audience", {})
    audience = {pid: audience_block(aud[pid]) for pid in ORDER if aud.get(pid) and audience_block(aud[pid])}
    web = cur["platforms"].get("website", {})
    ig = cur["platforms"].get("instagram", {})
    pg = cur.get("paginegiappe", {})
    kit = {
        "updated": {"iso": cur["captured_at"], **fmt_date(cur["captured_at"])},
        "window": {**cur["window"], "start_fmt": fmt_date(cur["window"]["start"]), "end_fmt": fmt_date(cur["window"]["end"])},
        "totals": {
            "community": {"value": community, "fmt": both(fmt_num, community)} if community else None,
            "social_views": {"value": views_total, "fmt": both(fmt_num, views_total)} if views_total else None,
            "site_users": stat("active_users", web.get("active_users")),
            "instagram_followers": stat("followers", ig.get("followers"), prev.get("platforms", {}).get("instagram", {}).get("followers")),
            "instagram_views": stat("views", ig.get("views")),
        },
        "platforms": platforms,
        "audience": audience,
        "paginegiappe": {k: v for k, v in pg.items()},
        "history_months": [s["month"] for _, s in snaps],
    }
    OUT.write_text(json.dumps(kit, ensure_ascii=False, indent=2) + "\n")
    print(f"Scritto {OUT.relative_to(ROOT)} da {snaps[-1][0].name}"
          + (f" (confronto con {snaps[-2][0].name})" if len(snaps) > 1 else ""))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "build":
        build()
    elif cmd == "check":
        p = Path(sys.argv[2])
        sys.exit(0 if check(json.loads(p.read_text()), p.name) else 1)
    elif cmd == "contenuti":
        p = Path(sys.argv[2])
        snap = json.loads(p.read_text())
        snap["paginegiappe"], src = pg_counts()
        p.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n")
        print(f"Contenuti paginegiappe.it da {src}: {snap['paginegiappe']}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
