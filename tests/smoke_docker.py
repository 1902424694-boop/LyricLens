"""Check a running LyricLens container from the host, with no third-party dependencies."""

import json
import os
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

BASE = f"http://127.0.0.1:{int(os.getenv('LYRICLENS_PORT', '8080'))}"
opener = build_opener(ProxyHandler({}))


def fetch(path, payload=None):
    body = json.dumps(payload).encode() if payload is not None else None
    request = Request(BASE + path, data=body, headers={"Content-Type": "application/json"})
    with opener.open(request, timeout=10) as response:
        assert response.status == 200, (path, response.status)
        return response.read()


def main():
    assert json.loads(fetch("/api/health"))["status"] == "ok"
    page = fetch("/").decode()
    assert "LyricLens" in page
    for asset in ["chart.umd.js", "samples.js", "studio.css", "favicon.svg"]:
        assert f"assets/{asset}" in page
        assert fetch(f"/assets/{asset}"), asset
    print("Health, homepage and four static assets OK")

    payload = {"lyrics": "[Verse]\nLine one\n[Chorus]\nRepeat\nRepeat", "demo": True}
    result = json.loads(fetch("/api/analyze", payload))
    assert result["meta"]["mode"] == "demo"
    lines = result["translation"]["lines"]
    assert [line["index"] for line in lines] == [1, 2, 3]
    assert [line["original"] for line in lines] == ["Line one", "Repeat", "Repeat"]
    print("Demo retains all three lines in order")

    try:
        fetch("/api/analyze", {"lyrics": "[Chorus]", "demo": True})
    except HTTPError as exc:
        assert exc.code == 422, exc.code
    else:
        raise AssertionError("Expected HTTP 422 for a heading without lyrics")
    print("Invalid lyrics rejected with HTTP 422")


if __name__ == "__main__":
    main()
