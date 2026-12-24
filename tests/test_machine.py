import unittest, json, tempfile, shutil, hashlib, datetime as dt, os
from pathlib import Path
from unittest import mock
from engine import gates, youtube as yt, run
class T(unittest.TestCase):
    def setUp(s):
        s.d = Path(tempfile.mkdtemp()); s.p = [mock.patch.object(gates, "ROOT", s.d), mock.patch.object(yt, "ROOT", s.d), mock.patch.object(run, "ROOT", s.d)]; [p.start() for p in s.p]
        s.calls = []; s.mine = "UC1"; s.boom = False
        def http(method, url, token=None, body=None, headers=None, raw=False):
            m, u, b = method, url, body
            s.calls.append((m, u, b))
            if "oauth2" in u: return {"access_token": "x"}
            if "channels" in u: return {"items": [{"id": s.mine}]}
            if "uploadType" in u: return mock.Mock(headers={"Location": "http://up"})
            if s.boom: raise OSError("line dropped")
            return {"id": "vid1"}
        s.p.append(mock.patch.object(yt, "http", http)); s.p[-1].start()
        c = json.loads(json.dumps(gates.CH)); c["viral-lab"]["youtube_id"] = "UC1"; s.c = c
        s.p += [mock.patch.dict(gates.CH, c), mock.patch.dict(os.environ, {"YT_CLIENT_ID": "a", "YT_CLIENT_SECRET": "b", "YT_REFRESH_VIRAL": "c"})]; [p.start() for p in s.p[-2:]]
    def tearDown(s): [p.stop() for p in s.p]; shutil.rmtree(s.d)
    def ep(s, slug="viral-lab/a", **k):
        f = s.d / "episodes" / slug; f.mkdir(parents=True); (f / "scenes.py").write_text("")
        e = {"channel": slug.split("/")[0], "title": "T " + slug, "description": "d", "angle": "a", "trick": "t", "inspired_by": {}, "sources": [], "lines": ["one two three four five six " + slug], **k}; (f / "episode.json").write_text(json.dumps(e))
        o = s.d / "out" / slug; o.mkdir(parents=True); (o / "short.mp4").write_bytes(b"v")
        (o / "report.json").write_text(json.dumps({"ok": True, "sha256": hashlib.sha256(b"v").hexdigest(), "script_sha256": hashlib.sha256((f / "episode.json").read_bytes()).hexdigest()})); return slug
    def test_good_script_passes(s): s.assertEqual(gates.check(s.ep()), [])
    def test_dta_is_refused(s): s.assertIn("DTA", gates.check(s.ep("dta/x"))[0])
    def test_sources_needed(s): s.assertTrue(any("sources" in b for b in gates.check(s.ep("simply-explained/x"))))
    def test_two_pages_of_one_site_is_one_source(s):
        q = [{"url": "https://www.a.com/1", "supports": "x"}, {"url": "https://a.com/2", "supports": "y"}]; s.assertTrue(gates.check(s.ep("simply-explained/x", sources=q)))
    def test_copied_wording_is_refused(s): s.assertTrue(any("inspired" in b for b in gates.check(s.ep(original_script="well one two three four five then"))))
    def test_repeat_is_refused(s): s.ep(); s.assertTrue(any("too close" in b for b in gates.check(s.ep("viral-lab/b", lines=["one two three four five six viral-lab/a"]))))
    def test_path_escape(s):
        with s.assertRaises(SystemExit): gates.load("../../etc")
    def test_uploads_private(s):
        r = yt.upload(s.ep()); s.assertEqual(r["status"], "PRIVATE"); b = next(b for m, u, b in s.calls if "uploadType" in u); s.assertEqual(b["status"]["privacyStatus"], "private"); s.assertNotIn("publishAt", b["status"])
    def test_wrong_channel(s):
        x = s.ep(); s.mine = "UC2"
        with s.assertRaises(yt.Stop): yt.upload(x)
        s.assertFalse(any("uploadType" in u for _, u, _ in s.calls)); s.assertEqual(yt.state(x), {})
    def test_changed_file(s):
        x = s.ep(); (s.d / "out" / x / "short.mp4").write_bytes(b"other")
        with s.assertRaises(yt.Stop): yt.upload(x)
    def test_unclear_upload_is_not_repeated(s):
        x = s.ep(); s.boom = True
        with s.assertRaises(OSError): yt.upload(x)
        s.boom = False
        with s.assertRaises(yt.Stop): yt.upload(x)
        s.assertNotIn(yt.state(x)["status"], (None, "REBUILD", "BUILT"))
    def test_veto_gives_24_hours_and_stop_works(s):
        gates.CH["viral-lab"]["publish"] = "veto"; x = s.ep(); r = yt.upload(x); at = dt.datetime.fromisoformat(r["publish_at"])
        s.assertGreaterEqual(at - dt.datetime.now(dt.timezone.utc), dt.timedelta(hours=23, minutes=59)); s.assertEqual((at.hour, at.minute), (17, 31))
        yt.save(x, stop=True); r = yt.control(x); s.assertEqual(r["status"], "STOPPED"); s.assertNotIn("publishAt", s.calls[-1][2]["status"])
    def test_one_video_a_day(s):
        gates.CH["viral-lab"]["publish"] = "veto"; a = yt.upload(s.ep()); b = yt.upload(s.ep("viral-lab/b")); s.assertNotEqual(a["publish_at"][:10], b["publish_at"][:10])
if __name__ == "__main__": unittest.main()
