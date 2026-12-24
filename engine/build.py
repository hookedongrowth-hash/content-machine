"""python -m engine.build <channel/slug> [--frames 1.5,8,...]"""
import sys, json, hashlib, importlib.util, subprocess, os, re, datetime as dt
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
FPS = 30; SR = 24000

def fonts():
    import shutil
    d = Path.home() / ".local/share/fonts/content-machine"; d.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "fonts").glob("*.ttf"):
        if not (d / f.name).exists(): shutil.copy(f, d)
    subprocess.run(["fc-cache", "-f", str(d)], check=False)

class Episode:
    def __init__(s, starts, ends, words, total): s.starts, s.ends, s.words, s.total = starts, ends, words, total
    def line(s, t):
        i = 0
        for k, a in enumerate(s.starts):
            if t >= a - .12: i = k
        return i
    def at(s, line, word, end=False):
        """Moment a word is spoken, so the drawing can hit it."""
        from .voice import norm
        for w, a, b in s.words[line]:
            if norm(w) == norm(word): return b if end else a
        raise KeyError(f"'{word}' is not in line {line+1}")
    def chunk(s, t):
        for L in s.words:
            if not L or t < L[0][1] - .1 or t > L[-1][2] + .25: continue
            groups, cur = [], []
            for w in L:
                cur.append(w)
                if len(cur) == 4 or re.search(r"[.,?!]$", w[0]) or sum(len(x[0]) for x in cur) > 17: groups.append(cur); cur = []
            if cur: groups.append(cur)
            for g, nx in zip(groups, groups[1:] + [None]):
                if t < (nx[0][1] if nx else 1e9): return g

def scene(folder):
    sp = importlib.util.spec_from_file_location("scenes", folder / "scenes.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m

def frame(m, E, t, S, c):
    from . import draw
    c.save(); m.draw(c, t, E); c.restore(); draw.captions(c, E, t, m.CAPTIONS)

def chunk_render(a):
    folder, E, f0, f1, out = a
    import cairocffi as cairo, cv2
    m = scene(Path(folder)); S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); c = cairo.Context(S)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", out], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        frame(m, E, i / FPS, S, c); S.flush()
        p.stdin.write(cv2.cvtColor(np.frombuffer(S.get_data(), np.uint8).reshape(1920, 1080, 4), cv2.COLOR_BGRA2RGB).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError("Video encoder failed")
    return out

def prepare(slug):
    from . import gates, voice
    bad = gates.check(slug)
    if bad: raise SystemExit("STOPPED\n- " + "\n- ".join(bad))
    folder, e = gates.load(slug); c = gates.CH[e["channel"]]
    t, starts, ends, W, clips, match = .15, [], [], [], [], []
    gaps = e.get("gaps", [.28] * len(e["lines"]))
    for i, l in enumerate(e["lines"]):
        a = voice.say(l, c["voice"], c["speed"]); ws, m = voice.align(a, l); match.append(round(m, 2))
        starts.append(t); clips.append((t, a)); W.append([(w, x + t, y + t) for w, x, y in ws]); t += len(a) / SR; ends.append(t); t += gaps[i]
    return folder, e, c, Episode(starts, ends, W, t + e.get("tail", .9)), clips, match

def main():
    slug = sys.argv[1].strip("/"); fonts()
    folder, e, c, E, clips, match = prepare(slug)
    out = ROOT / "out" / slug; out.mkdir(parents=True, exist_ok=True); m = scene(folder)
    if "--frames" in sys.argv:
        import cairocffi as cairo, cv2
        ts = [float(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(",")]; tiles = []
        for t in ts:
            S = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1080, 1920); frame(m, E, t, S, cairo.Context(S)); S.flush()
            tiles.append(cv2.resize(np.frombuffer(S.get_data(), np.uint8).reshape(1920, 1080, 4)[:, :, :3], (432, 768), interpolation=cv2.INTER_AREA))
        n = min(5, len(tiles)); tiles += [np.zeros_like(tiles[0])] * (-len(tiles) % n)
        cv2.imwrite(str(out / "sheet.jpg"), np.vstack([np.hstack(tiles[i:i+n]) for i in range(0, len(tiles), n)]))
        print("total", round(E.total, 1), "starts", [round(x, 1) for x in E.starts], "match", match); return
    N = int(E.total * FPS); k = os.cpu_count() or 2; cut = [N * i // k for i in range(k + 1)]
    with ProcessPoolExecutor(k) as ex:
        parts = list(ex.map(chunk_render, [(str(folder), E, cut[i], cut[i+1], str(out / f"p{i}.mp4")) for i in range(k)]))
    (out / "l.txt").write_text("".join(f"file '{Path(p).name}'\n" for p in parts))
    A = np.zeros(int(E.total * SR) + SR * 2)
    for t, a in clips: i = int(t * SR); A[i:i+len(a)] += a * (.5 / max(.05, np.sqrt(np.mean(a**2)) * 4))
    for t, a, g in m.sounds(E):
        i = int(max(0, t) * SR); a = a[:max(0, len(A) - i)]; A[i:i+len(a)] += a * g
    A = A[:int(E.total * SR)]; (out / "a.f32").write_bytes(np.tanh(A * .9).astype(np.float32).tobytes())
    v = out / "short.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(out / "l.txt"), "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(out / "a.f32"),
        "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(v)], check=True)
    for p in parts + [str(out / "l.txt"), str(out / "a.f32")]: os.remove(p)
    # quality checks on the finished file
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(v), "-af", "ebur128=peak=true", "-vf", "freezedetect=n=0.0005:d=2.5", "-f", "null", "-"], capture_output=True, text=True).stderr
    summ = log[log.rfind("Summary:"):]
    I = float(re.search(r"I:\s+(-?[\d.]+)", summ)[1]); tp = float(re.search(r"Peak:\s+(-?[\d.]+)", summ)[1])
    lo, hi = c["seconds"]; q = {
        "length": [round(E.total, 1), lo <= E.total <= hi], "voice_says_script": [min(match), min(match) >= .8],
        "loudness": [I, abs(I + 14) <= 1.5], "peak": [tp, tp <= -.5], "frozen_picture": [log.count("freeze_start"), "freeze_start" not in log]}
    stamp = lambda x: f"{int(x//3600):02}:{int(x//60%60):02}:{int(x%60):02},{int(x%1*1000):03}"
    (out / "captions.srt").write_text("\n".join(f"{i+1}\n{stamp(a)} --> {stamp(b)}\n{l}\n" for i, (a, b, l) in enumerate(zip(E.starts, E.ends, e["lines"]))))
    rep = {"slug": slug, "built": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "ok": all(x[1] for x in q.values()), "checks": q,
           "sha256": hashlib.sha256(v.read_bytes()).hexdigest(), "script_sha256": hashlib.sha256((folder / "episode.json").read_bytes()).hexdigest()}
    (out / "report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))
    if not rep["ok"]: raise SystemExit("STOPPED: quality check failed")
if __name__ == "__main__": main()
