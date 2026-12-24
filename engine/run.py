"""What GitHub runs. Controls first (stop / go), then builds anything new, then uploads it."""
import subprocess, sys, os
from . import youtube as yt
from .gates import ROOT, CH
def slugs(): return sorted(str(p.parent.relative_to(ROOT / "episodes")) for p in (ROOT / "episodes").glob("*/*/episode.json"))
def main():
    fails = 0; lines = []
    for s in slugs():
        try:
            r = yt.control(s)
            if r: lines.append(f"{s}: {r['status']} {r.get('publish_at','')}")
        except Exception as x: fails += 1; lines.append(f"{s}: control failed: {x}")
    todo = [s for s in slugs() if yt.state(s).get("status") in (None, "REBUILD", "BUILT")][:int(os.environ.get("MAX_BUILDS", 4))]
    for s in todo:
        ch = s.split("/")[0]
        if yt.state(s).get("status") == "BUILT" and not yt.ready(ch): continue
        p = subprocess.run([sys.executable, "-m", "engine.build", s], cwd=ROOT, capture_output=True, text=True); print(p.stdout[-1500:], p.stderr[-1500:])
        if p.returncode: fails += 1; why = (p.stdout + p.stderr).strip().splitlines()[-4:]; yt.save(s, status="FAILED", why=why); lines.append(f"{s}: FAILED {' '.join(why)}"); continue
        if not yt.ready(ch): yt.save(s, status="BUILT"); lines.append(f"{s}: built, no YouTube key for this channel yet"); continue
        try: r = yt.upload(s); lines.append(f"{s}: {r['status']} {r['link']} {r.get('publish_at','')}")
        except Exception as x: fails += 1; lines.append(f"{s}: upload stopped: {x}")
    out = "\n".join("- " + l for l in lines) or "- nothing to do"; print(out)
    if os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(out + "\n")
    return fails
if __name__ == "__main__": raise SystemExit(1 if main() else 0)
