"""Checks a script before anything is built. A failed check stops the video."""
import json, re, difflib
from pathlib import Path
from urllib.parse import urlparse
ROOT = Path(__file__).resolve().parent.parent
CH = json.loads((ROOT / "channels.json").read_text())

def words(s): return re.findall(r"[a-z0-9']+", s.lower())
def load(slug):
    folder = (ROOT / "episodes" / slug).resolve()
    if (ROOT / "episodes").resolve() not in folder.parents: raise SystemExit("Bad episode path")
    return folder, json.loads((folder / "episode.json").read_text())

def check(slug):
    folder, e = load(slug); bad = []
    c = CH.get(e.get("channel"))
    if not c: return [f"Unknown channel {e.get('channel')} (DTA is never built here)"]
    for k in ("title", "description", "lines", "angle"):
        if not e.get(k): bad.append(f"Missing {k}")
    if bad: return bad
    if len(e["title"]) > 70: bad.append("Title over 70 characters")
    if "\u2014" in json.dumps(e, ensure_ascii=False): bad.append("Em dash found")
    hosts = {urlparse(s["url"]).netloc.removeprefix("www.") for s in e.get("sources", [])
             if s["url"].startswith("https://") and s.get("supports")}
    if len(hosts) < c["min_sources"]: bad.append(f"Needs {c['min_sources']} sources from different sites, each saying what it supports")
    if c.get("needs_trick") and not (e.get("trick") and "inspired_by" in e): bad.append("Viral Lab needs 'trick' and 'inspired_by'")
    if not (folder / "scenes.py").exists(): bad.append("No scenes.py")
    mine = words(" ".join(e["lines"])); grams = {tuple(mine[i:i+5]) for i in range(len(mine) - 4)}
    for other in (ROOT / "episodes").glob("*/*/episode.json"):
        if other.parent == folder: continue
        o = json.loads(other.read_text()); ow = words(" ".join(o["lines"]))
        og = {tuple(ow[i:i+5]) for i in range(len(ow) - 4)}
        if grams and len(grams & og) / len(grams) > .15: bad.append(f"Script too close to {other.parent.name}")
        if difflib.SequenceMatcher(None, e["title"].lower(), o["title"].lower()).ratio() > .85: bad.append(f"Title too close to {other.parent.name}")
    src = e.get("original_script")  # pasted transcript of the inspiration, checked then never published
    if src:
        ow = words(src); og = {tuple(ow[i:i+5]) for i in range(len(ow) - 4)}
        if grams & og: bad.append("Shares wording with the video that inspired it")
    return bad
