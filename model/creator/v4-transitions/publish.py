#!/usr/bin/env python3
import json, sys, urllib.request, urllib.error, subprocess, time
from pathlib import Path
sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
BASE = Path(__file__).resolve().parent
STATE = BASE / "publish-state.json"
IG = "conn_ab8c736e923d4182"
CAPTION = "Arlecchino ⚡ #genshinimpact #arlecchino #animeedit #montagem #reels"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): raise RuntimeError("redirect refused")
OPENER = urllib.request.build_opener(NoRedirect())
def api(method, path, body=None, idem=None):
    req = urllib.request.Request("https://api.uplika.com" + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", **({"Idempotency-Key": idem} if idem else {})})
    add_surrogate_to_request(req, "custom.uplika-api", allowed_hosts=["api.uplika.com"])
    try:
        with OPENER.open(req, timeout=60) as r:
            return r.status, read_json_response(r)
    except urllib.error.HTTPError as e:
        raw = e.read()[:1000]
        print(f"HTTP {e.code} {method} {path}: {raw!r}", flush=True)
        raise SystemExit(f"HTTP {e.code}")
def upload(path, ctype):
    st, pre = api("POST", "/v1/media/presign",
                  {"fileName": path.name, "contentType": ctype, "bytes": path.stat().st_size})
    d = pre.get("data", pre)
    r = subprocess.run(["curl","-sS","-o","/dev/null","-w","%{http_code}",
        "-X","PUT","-H",f"Content-Type: {d.get('contentType', ctype)}",
        "--data-binary",f"@{path}", d["uploadUrl"]],
        capture_output=True, text=True, timeout=300)
    assert r.stdout.strip() in ("200","201","204"), (r.stdout, r.stderr[-300:])
    api("POST", f"/v1/media/{d['id']}/complete", {})
    return d["id"]
state = json.loads(STATE.read_text()) if STATE.exists() else {"media": {}}
if "post" in state:
    print("already posted", json.dumps(state["post"], indent=2)); sys.exit(0)
# dedupe check scheduled untouched + no duplicate caption live
_, live = api("GET", "/v1/posts?limit=100&status=scheduled")
print("live scheduled count:", len(live.get("data", [])))
for f, ct in [(BASE/"best-edit.mp4","video/mp4"), (BASE/"cover.jpg","image/jpeg")]:
    if f.name not in state["media"]:
        state["media"][f.name] = upload(f, ct)
        STATE.write_text(json.dumps(state, indent=2))
        print("uploaded", f.name, state["media"][f.name], flush=True)
body = {"content": CAPTION, "accountIds": [IG],
        "mediaIds": [state["media"]["best-edit.mp4"]],
        "options": {"instagram": {"contentType": "reel", "shareToFeed": True,
                    "coverMediaId": state["media"]["cover.jpg"]}}}
st, resp = api("POST", "/v1/posts", body, idem="arlecchino-v4-2026-12-16")
d = resp.get("data", resp)
state["post"] = d
STATE.write_text(json.dumps(state, indent=2))
print("POST", json.dumps(d, indent=2))
pid = d.get("id")
for i in range(12):
    time.sleep(10)
    _, got = api("GET", f"/v1/posts/{pid}")
    g = got.get("data", got)
    print("poll", i, g.get("status"), [(t.get("platform"), t.get("status"), t.get("url") or t.get("permalink") or t.get("externalUrl")) for t in g.get("targets", [])], flush=True)
    state["poll"] = g
    STATE.write_text(json.dumps(state, indent=2))
    if g.get("status") in ("published","failed","completed","error"):
        break
print("FINAL", json.dumps(state.get("poll", d), indent=2))
