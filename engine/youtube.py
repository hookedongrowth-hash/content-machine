"""Uploads and controls. Safeguards from the ChatGPT version: right channel only, checked file only, never a silent second try."""
import json, os, hashlib, urllib.request, urllib.parse, urllib.error, datetime as dt
from zoneinfo import ZoneInfo
from pathlib import Path
from .gates import CH, ROOT, load
API = "https://www.googleapis.com"
class Stop(Exception): pass
def http(method, url, token=None, body=None, headers=None, raw=False):
    h = dict(headers or {})
    if token: h["Authorization"] = "Bearer " + token
    if body is not None and not isinstance(body, bytes): body = json.dumps(body).encode(); h["Content-Type"] = "application/json"
    r = urllib.request.urlopen(urllib.request.Request(url, data=body, method=method, headers=h), timeout=600)
    return r if raw else json.loads(r.read() or b"{}")
def ready(ch): return bool(os.environ.get("YT_CLIENT_ID") and os.environ.get("YT_REFRESH_" + CH[ch]["secret"]) and CH[ch]["youtube_id"])
def token(ch):
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_" + CH[ch]["secret"]], "grant_type": "refresh_token"}).encode()
    t = http("POST", "https://oauth2.googleapis.com/token", body=d, headers={"Content-Type": "application/x-www-form-urlencoded"})["access_token"]
    mine = [x["id"] for x in http("GET", API + "/youtube/v3/channels?part=id&mine=true", t).get("items", [])]
    if mine != [CH[ch]["youtube_id"]]: raise Stop(f"Signed-in channel {mine} is not {CH[ch]['name']}. Nothing uploaded.")
    return t
def state_path(slug): return ROOT / "state" / (slug + ".json")
def state(slug): p = state_path(slug); return json.loads(p.read_text()) if p.exists() else {}
def save(slug, **k): p = state_path(slug); p.parent.mkdir(parents=True, exist_ok=True); s = {**state(slug), **k}; p.write_text(json.dumps(s, indent=1)); return s
def slot(ch, now=None):
    """Next free day for this channel at 17:31 Brussels, at least 24 hours away so there is time to say stop."""
    now = now or dt.datetime.now(dt.timezone.utc); tz = ZoneInfo("Europe/Brussels")
    taken = {json.loads(p.read_text()).get("publish_at", "")[:10] for p in (ROOT / "state" / ch).glob("*.json")}
    d = (now + dt.timedelta(hours=24)).astimezone(tz)
    x = d.replace(hour=17, minute=31, second=0, microsecond=0)
    while x < d or x.date().isoformat() in taken: x += dt.timedelta(days=1)
    return x
def describe(e):
    s = e["description"] + "\n\nDrawn in code. Narration is AI generated."
    if e.get("sources"): s += "\n\nSources:\n" + "\n".join(x["url"] for x in e["sources"])
    return s
def upload(slug):
    folder, e = load(slug); ch = e["channel"]; c = CH[ch]; out = ROOT / "out" / slug; rep = json.loads((out / "report.json").read_text()); v = (out / "short.mp4").read_bytes(); st = state(slug)
    if st.get("video_id") or st.get("status") == "UPLOAD_PENDING": raise Stop("Already uploaded, or an earlier upload ended unclearly. Check YouTube Studio first.")
    if not rep["ok"] or hashlib.sha256(v).hexdigest() != rep["sha256"] or hashlib.sha256((folder / "episode.json").read_bytes()).hexdigest() != rep["script_sha256"]: raise Stop("File or script changed after the checks. Nothing uploaded.")
    t = token(ch); status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": bool(e.get("looks_real", False))}; at = None
    if c["publish"] == "veto": at = slot(ch); status["publishAt"] = at.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    save(slug, status="UPLOAD_PENDING", sha256=rep["sha256"])
    r = http("POST", API + "/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", t, {"snippet": {"title": e["title"], "description": describe(e), "tags": e.get("tags", []), "categoryId": c["category"]}, "status": status},
             {"X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(len(v))}, raw=True)
    vid = http("PUT", r.headers["Location"], t, v, {"Content-Type": "video/mp4"})["id"]
    return save(slug, status="SCHEDULED" if at else "PRIVATE", video_id=vid, link=f"https://youtu.be/{vid}", title=e["title"], uploaded=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), **({"publish_at": at.isoformat()} if at else {}))
def control(slug):
    """'stop': true keeps a video private. 'go': true schedules a private one."""
    s = state(slug); ch = slug.split("/")[0]
    if not s.get("video_id") or not (s.get("stop") or s.get("go")): return None
    t = token(ch); status = {"privacyStatus": "private", "selfDeclaredMadeForKids": False}; at = None
    if not s.get("stop"): at = slot(ch); status["publishAt"] = at.astimezone(dt.timezone.utc).isoformat().replace("+00:00", "Z")
    http("PUT", API + "/youtube/v3/videos?part=status", t, {"id": s["video_id"], "status": status})
    return save(slug, status="SCHEDULED" if at else "STOPPED", stop=False, go=False, publish_at=at.isoformat() if at else "")
