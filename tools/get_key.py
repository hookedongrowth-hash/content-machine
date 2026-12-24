"""Run once per channel ON YOUR OWN COMPUTER:  python3 tools/get_key.py path/to/client_secret.json
Sign in, pick the channel, and it prints the key to paste into GitHub. Never paste it into a chat."""
import sys, json, http.server, urllib.parse, urllib.request, webbrowser, secrets
c = json.load(open(sys.argv[1]))["installed"]; st = secrets.token_urlsafe(16); got = {}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        q = dict(urllib.parse.parse_qsl(urllib.parse.urlparse(s.path).query))
        if q.get("state") == st: got.update(q)
        s.send_response(200); s.end_headers(); s.wfile.write(b"Done. Go back to the terminal.")
    def log_message(s, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), H); uri = f"http://127.0.0.1:{srv.server_port}"
webbrowser.open("https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode({"client_id": c["client_id"], "redirect_uri": uri, "response_type": "code", "scope": "https://www.googleapis.com/auth/youtube", "access_type": "offline", "prompt": "consent select_account", "state": st}))
while "code" not in got and "error" not in got: srv.handle_request()
if "error" in got: sys.exit("Google said: " + got["error"])
def post(u, d): return json.load(urllib.request.urlopen(u, urllib.parse.urlencode(d).encode()))
r = post("https://oauth2.googleapis.com/token", {"client_id": c["client_id"], "client_secret": c["client_secret"], "code": got["code"], "grant_type": "authorization_code", "redirect_uri": uri})
me = json.load(urllib.request.urlopen(urllib.request.Request("https://www.googleapis.com/youtube/v3/channels?part=id,snippet&mine=true", headers={"Authorization": "Bearer " + r["access_token"]})))["items"][0]
print("\nChannel:   ", me["snippet"]["title"], "\nChannel ID:", me["id"], " (this one is safe to share)\nSecret key:", r["refresh_token"], " (GitHub only)")
