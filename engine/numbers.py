"""Weekly: our own numbers, plus small channels with a video far above their normal. Replaces paid breakout data."""
import json, datetime as dt, urllib.parse
from . import youtube as yt
from .gates import ROOT, CH
def get(t, path, **q): return yt.http("GET", yt.API + "/youtube/v3/" + path + "?" + urllib.parse.urlencode(q), t)
def main():
    today = dt.date.today().isoformat(); own = []; keys = [c for c in CH if yt.ready(c)]
    if not keys: print("No YouTube keys yet"); return
    for ch in keys:
        t = yt.token(ch); st = {json.loads(p.read_text()).get("video_id"): p.stem for p in (ROOT / "state" / ch).glob("*.json")}; st.pop(None, None); ids = list(st)
        for i in range(0, len(ids), 50):
            for v in get(t, "videos", part="statistics,status", id=",".join(ids[i:i+50])).get("items", []):
                own.append({"channel": ch, "episode": st[v["id"]], "privacy": v["status"]["privacyStatus"], "views": int(v["statistics"].get("viewCount", 0)), "likes": int(v["statistics"].get("likeCount", 0)), "comments": int(v["statistics"].get("commentCount", 0))})
    (ROOT / "stats" / f"own-{today}.json").write_text(json.dumps(own, indent=1))
    t = yt.token(keys[0]); after = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=14)).strftime("%Y-%m-%dT%H:%M:%SZ"); hits = []
    for ch, qs in json.loads((ROOT / "searches.json").read_text()).items():
        for q in qs:
            ids = [x["id"]["videoId"] for x in get(t, "search", part="id", type="video", q=q, order="viewCount", videoDuration="short", publishedAfter=after, relevanceLanguage="en", maxResults=25).get("items", [])]
            if not ids: continue
            vs = get(t, "videos", part="snippet,statistics", id=",".join(ids)).get("items", [])
            cs = {c["id"]: c["statistics"] for c in get(t, "channels", part="statistics", id=",".join({v["snippet"]["channelId"] for v in vs})).get("items", [])}
            for v in vs:
                c = cs.get(v["snippet"]["channelId"], {}); usual = int(c.get("viewCount", 0)) / max(1, int(c.get("videoCount", 1))); views = int(v["statistics"].get("viewCount", 0))
                if int(c.get("videoCount", 0)) >= 10 and views > 10000 and views > 10 * usual: hits.append({"for": ch, "search": q, "title": v["snippet"]["title"], "url": "https://youtu.be/" + v["id"], "channel": v["snippet"]["channelTitle"], "views": views, "times_usual": round(views / max(1, usual), 1)})
    best = {h["url"]: h for h in sorted(hits, key=lambda h: h["times_usual"])}
    (ROOT / "stats" / f"breakouts-{today}.json").write_text(json.dumps(sorted(best.values(), key=lambda h: -h["times_usual"])[:60], indent=1, ensure_ascii=False)); print(len(own), "own videos,", len(best), "breakouts")
if __name__ == "__main__": main()
