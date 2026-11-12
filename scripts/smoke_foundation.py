"""HTTP smoke for an already running foundation service, without third parties."""

import argparse
import json
import re
from urllib.error import HTTPError
from urllib.request import urlopen

parser = argparse.ArgumentParser()
parser.add_argument("--base-url", default="http://127.0.0.1:10000")
args = parser.parse_args()
base = args.base_url.rstrip("/")


def get(path):
    with urlopen(base + path, timeout=10) as response:
        return response.headers, response.read().decode()


headers, raw = get("/api/health")
health = json.loads(raw)
assert health["status"] == "ok"
assert health["simulation_available"] is False
assert health["model_version"] == "not_implemented"
headers, html = get("/")
assert "text/html" in headers["Content-Type"]
assert '<div id="root">' in html
assets = re.findall(r'(?:src|href)="(/assets/[^\"]+)"', html)
assert assets, "No compiled assets in index.html"
for path in assets:
    asset_headers, content = get(path)
    assert content
    assert "text/html" not in asset_headers["Content-Type"]
for path in ["/api/missing", "/assets/missing.js"]:
    try:
        get(path)
        raise AssertionError(f"Expected 404 for {path}")
    except HTTPError as error:
        assert error.code == 404
        assert "application/json" in error.headers["Content-Type"]
        assert json.load(error)["error"]["code"] == "http_404"
print(f"PASS: health, compiled HTML, {len(assets)} assets, API/asset 404s at {base}")
