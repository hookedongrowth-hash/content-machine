"""Free British narration (Kokoro, Apache 2.0) plus word timings (Whisper)."""
import hashlib, os, re, shutil, time, urllib.request, difflib
from pathlib import Path
import numpy as np
SR = 24000
CACHE = Path(os.environ.get("CM_CACHE", Path.home() / ".cache/content-machine")); CACHE.mkdir(parents=True, exist_ok=True)
HF = "https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/"
_s = _t = None
def _get(rel):
    p = CACHE / Path(rel).name
    if not p.exists():
        tmp = p.with_suffix(".part")
        for n in range(6):                  # the model host sometimes asks us to slow down
            try:
                with urllib.request.urlopen(urllib.request.Request(HF + rel, headers={"User-Agent": "content-machine/1.0"}), timeout=120) as r, open(tmp, "wb") as f: shutil.copyfileobj(r, f)
                break
            except OSError:
                if n == 5: raise
                time.sleep(10 * 2 ** n)
        tmp.rename(p)
    return p
def say(text, voice, speed=1.0):
    global _s, _t
    f = CACHE / ("v_" + hashlib.sha256(f"{voice}|{speed}|{text}".encode()).hexdigest()[:20] + ".npy")
    if f.exists(): return np.load(f)
    if _s is None:
        import onnxruntime as ort
        from kokoro_onnx.tokenizer import Tokenizer
        _s, _t = ort.InferenceSession(str(_get("onnx/model.onnx"))), Tokenizer()
    V = np.fromfile(_get(f"voices/{voice}.bin"), dtype=np.float32).reshape(-1, 1, 256)
    k = _t.tokenize(_t.phonemize(text, "en-gb"))
    a = _s.run(None, {"input_ids": np.array([[0, *k, 0]], dtype=np.int64), "style": V[len(k)],
                      "speed": np.array([speed], dtype=np.float32)})[0].ravel()
    on = np.where(np.abs(a) > .012)[0]
    a = a[max(0, on[0] - 700): on[-1] + 1900]
    np.save(f, a); return a

def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())
_w = None
def align(audio, text):
    """Returns [(word, start, end)] for the script's own words, and how well the voice matched it."""
    global _w
    if _w is None:
        from faster_whisper import WhisperModel
        _w = WhisperModel("base.en", device="cpu", compute_type="int8")
    x = np.interp(np.arange(0, len(audio), SR / 16000), np.arange(len(audio)), audio).astype(np.float32)
    seg, _ = _w.transcribe(x, word_timestamps=True, beam_size=3)   # no hint given, so a wrong word shows up
    heard = [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
    mine = [w for w in text.split() if norm(w)]
    m = difflib.SequenceMatcher(None, [norm(w) for w in mine], [h[0] for h in heard], autojunk=False)
    t = [None] * len(mine); n = 0
    for a, b, size in m.get_matching_blocks():
        for j in range(size): t[a + j] = heard[b + j][1:]; n += 1
    dur = len(audio) / SR; i = 0
    while i < len(t):                       # share gaps between known neighbours
        if t[i] is None:
            j = i
            while j < len(t) and t[j] is None: j += 1
            lo = t[i-1][1] if i else 0.; hi = t[j][0] if j < len(t) else dur
            for k in range(i, j): t[k] = (lo + (hi-lo)*(k-i)/(j-i), lo + (hi-lo)*(k-i+1)/(j-i))
            i = j
        else: i += 1
    return [(w, *p) for w, p in zip(mine, t)], n / max(1, len(mine))
