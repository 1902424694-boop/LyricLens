"""Offline regression tests. Intercept HTTPX below the real OpenAI SDK."""

import json
import socket

import httpx
import pytest
from fastapi.testclient import TestClient

import app

LYRICS = "[Verse]\nThis is a line\n\n[Chorus]\nSing it twice\nSing it twice"
ORIGINALS = ["This is a line", "Sing it twice", "Sing it twice"]
SERVER_URL = "https://default.example/v1"
CUSTOM_URL = "https://music.example/v1"
SERVER_KEY = "fake-server-credential"
USER_KEY = "fake-user-credential"


@pytest.fixture(autouse=True)
def isolated_config(monkeypatch):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", "")
    monkeypatch.setattr(app, "DEFAULT_BASE_URL", SERVER_URL)
    monkeypatch.setattr(app, "DEFAULT_MODEL", "test-model")
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **kw: pytest.fail("Unexpected DNS lookup"))


@pytest.fixture
def client():
    with TestClient(app.app) as client:
        yield client


def completion(content):
    return httpx.Response(
        200,
        json={
            "id": "test",
            "object": "chat.completion",
            "created": 1,
            "model": "mock",
            "choices": [
                {"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}
            ],
        },
    )


@pytest.fixture
def result():
    return app.build_demo_analysis(LYRICS).model_dump()


@pytest.fixture(autouse=True)
def upstream(monkeypatch):
    requests, responses = [], []

    async def send(self, request):
        requests.append(request)
        if not responses:
            pytest.fail("Unexpected upstream request")
        response = responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(httpx.AsyncHTTPTransport, "handle_async_request", send)
    return requests, responses


def resolve_as(monkeypatch, *addresses):
    def resolve(host, port, *args, **kwargs):
        return [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, port)) for ip in addresses]

    monkeypatch.setattr(socket, "getaddrinfo", resolve)


def analyze(client, **fields):
    return client.post("/api/analyze", json={"lyrics": LYRICS, **fields})


def test_frontend_and_health(client, monkeypatch):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    page = client.get("/")
    assert page.status_code == 200 and "歌词输入台" in page.text
    assert client.get("/static/index.html").content == page.content
    for asset in ["samples.js", "chart.umd.js", "studio.css", "favicon.svg"]:
        assert f"assets/{asset}" in page.text
        assert client.get(f"/assets/{asset}").status_code == 200
        assert client.get(f"/static/assets/{asset}").status_code == 200
    assert client.get("/api/health").json() == {
        "status": "ok",
        "backend_key_configured": True,
        "mode": "live",
    }


def test_same_origin_json_only(client):
    headers = {"Origin": "https://other.example"}
    assert client.post("/api/analyze", json={"lyrics": LYRICS}, headers=headers).status_code == 403
    preflight = client.options("/api/analyze", headers={**headers, "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in preflight.headers
    assert client.post("/api/analyze", content=LYRICS).status_code == 415
    assert (
        client.post(
            "/api/analyze", json={"lyrics": LYRICS}, headers={"Origin": "http://testserver"}
        ).status_code
        == 200
    )


@pytest.mark.parametrize(
    "invalid",
    [
        {"lyrics": " " * 100},
        {"lyrics": "[Verse]\n[Chorus]"},
        {"lyrics": "abc"},
        {"lyrics": "x" * 12001},
        {"target_language": " "},
        {"target_language": "Chinese\nanything"},
        {"title": "x" * 121},
        {"demo": "false"},
        {"config": {"api_key": "two\nlines"}},
        {"config": {"api_key": USER_KEY, "unknown": 1}},
        {"config": {"api_key": "x" * 4097}},
    ],
)
def test_invalid_requests(client, invalid):
    response = analyze(client, **invalid)
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)
    assert USER_KEY not in response.text and "input" not in response.text


def test_invalid_json_is_redacted(client):
    response = client.post(
        "/api/analyze", content='{"api_key":"' + USER_KEY, headers={"Content-Type": "application/json"}
    )
    assert response.status_code == 422 and USER_KEY not in response.text


def test_demo_without_credentials(client):
    response = analyze(client)
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["mode"] == "demo"
    assert [line["original"] for line in data["translation"]["lines"]] == ORIGINALS
    assert [line["index"] for line in data["translation"]["lines"]] == [1, 2, 3]


def test_demo_ignores_headers_for_source_language(client):
    data = analyze(client, lyrics="[副歌]\nOnly the words count!", demo=True).json()
    assert data["meta"]["source_language"] == "English"
    assert data["rhyme_structure"]["sections"][0]["lines"][0]["end_word"] == "count"
    data = analyze(client, lyrics="하늘 아래\nA new day", demo=True).json()
    assert data["meta"]["source_language"] == "Korean / English"


@pytest.mark.parametrize("sample,expected_count", list(zip(app.SAMPLES, [10, 8, 6], strict=True)))
def test_demo_full_match_and_language(client, monkeypatch, sample, expected_count):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    lines, curated = sample
    lyrics = " \r\n".join(lines)
    target = curated.meta.target_language
    result = analyze(client, demo=True, lyrics=lyrics, target_language=target, title="My title").json()
    assert result["meta"]["title"] == "My title"
    assert curated.meta.title != "My title"
    assert result["translation"] == curated.translation.model_dump()
    assert len(result["translation"]["lines"]) == expected_count
    for text, lang in [(lyrics, "Japanese"), (lyrics + "\nNew ending", target), (lines[1], target)]:
        data = analyze(client, demo=True, lyrics=text, target_language=lang).json()
        assert data["meta"]["target_language"] == lang
        assert all("仅展示原文" in line["translated"] for line in data["translation"]["lines"])
        assert [line["original"] for line in data["translation"]["lines"]] == app._lyric_lines(text)


@pytest.mark.parametrize("key", [None, "", "  "])
def test_never_send_server_key_to_overridden_url(client, monkeypatch, key):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    response = analyze(client, config={"base_url": CUSTOM_URL, "api_key": key})
    assert response.status_code == 400
    assert SERVER_KEY not in response.text


@pytest.mark.parametrize("override", [None, SERVER_URL + "/"])
def test_default_live_request(client, monkeypatch, upstream, result, override):
    requests, responses = upstream
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    responses.append(completion("```json\n" + json.dumps(result) + "\n```"))
    response = analyze(client, config={"base_url": override}, target_language="English")
    assert response.status_code == 200
    data = response.json()
    assert data["meta"]["mode"] == "live" and data["meta"]["model"] == "test-model"
    assert data["meta"]["target_language"] == "English"
    assert len(requests) == 1
    assert str(requests[0].url) == SERVER_URL + "/chat/completions"
    assert requests[0].headers["authorization"] == f"Bearer {SERVER_KEY}"
    assert SERVER_KEY not in response.text
    assert response.headers["cache-control"] == "no-store"


def test_server_configured_local_model(client, monkeypatch, upstream, result):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    monkeypatch.setattr(app, "DEFAULT_BASE_URL", "http://localhost:11434/v1")
    requests, responses = upstream
    responses.append(completion(json.dumps(result)))
    assert analyze(client).status_code == 200
    assert str(requests[0].url) == "http://localhost:11434/v1/chat/completions"


def test_user_key_public_endpoint_is_pinned(client, monkeypatch, upstream, result):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    monkeypatch.setenv("OPENAI_ORG_ID", "private-org")
    monkeypatch.setenv("OPENAI_PROJECT_ID", "private-project")
    monkeypatch.setenv(
        "OPENAI_CUSTOM_HEADERS", f"X-Internal: {SERVER_KEY}\nAuthorization: Bearer {SERVER_KEY}"
    )
    resolve_as(monkeypatch, "8.8.8.8")
    requests, responses = upstream
    responses.append(completion(json.dumps(result)))
    response = analyze(client, config={"base_url": CUSTOM_URL, "api_key": USER_KEY, "model": "user-model"})
    assert response.status_code == 200
    assert len(requests) == 1
    req = requests[0]
    assert req.url.host == "8.8.8.8" and req.headers["host"] == "music.example"
    assert req.extensions["sni_hostname"] == "music.example"
    assert req.headers["authorization"] == f"Bearer {USER_KEY}"
    assert "openai-organization" not in req.headers and "openai-project" not in req.headers
    assert "x-internal" not in req.headers
    assert int(req.headers["content-length"]) == len(req.content)
    assert json.loads(req.content)["model"] == "user-model"
    assert SERVER_KEY not in req.content.decode() and USER_KEY not in response.text


@pytest.mark.parametrize(
    "url",
    [
        "http://other.example",
        "file:///local",
        "https://user:pass@music.example",
        "https://music.example?key=private",
        "https://music.example/#fragment",
        "https://music.example:65536",
        "https://music.example\\wrong",
        "https:///v1",
    ],
)
def test_reject_invalid_custom_url(client, url):
    response = analyze(client, config={"base_url": url, "api_key": USER_KEY})
    assert response.status_code == 400
    assert USER_KEY not in response.text and url not in response.text


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1",
        "10.0.0.1",
        "169.254.169.254",
        "::1",
        "fc00::1",
        "fec0::1",
        "::ffff:192.168.1.1",
        "fe80::1",
        "0.0.0.0",
        "100.64.0.1",
        "224.0.0.1",
    ],
)
def test_reject_nonpublic_or_mixed_dns(client, monkeypatch, address):
    resolve_as(monkeypatch, "8.8.8.8", address)
    response = analyze(client, config={"base_url": CUSTOM_URL, "api_key": USER_KEY})
    assert response.status_code == 400


def test_dns_failure_is_safe(client, monkeypatch):
    def fail_dns(*args, **kwargs):
        raise socket.gaierror("sensitive DNS details")

    monkeypatch.setattr(socket, "getaddrinfo", fail_dns)
    response = analyze(client, config={"base_url": CUSTOM_URL, "api_key": USER_KEY})
    assert response.status_code == 400
    assert "sensitive" not in response.text


@pytest.mark.parametrize(
    "status,expected",
    [
        (307, 502),
        (400, 502),
        (401, 401),
        (403, 403),
        (404, 502),
        (408, 504),
        (422, 502),
        (429, 429),
        (500, 502),
        (503, 502),
    ],
)
def test_no_blind_retries_or_leaked_errors(client, monkeypatch, upstream, status, expected):
    monkeypatch.setattr(app, "DEFAULT_API_KEY", SERVER_KEY)
    requests, responses = upstream
    responses.append(
        httpx.Response(
            status,
            headers={"Location": CUSTOM_URL},
            json={"error": {"message": SERVER_KEY + " provider details"}},
        )
    )
    response = analyze(client)
    assert response.status_code == expected
    assert len(requests) == 1
    assert SERVER_KEY not in response.text and "provider details" not in response.text


@pytest.mark.parametrize("failure,expected", [(httpx.ReadTimeout, 504), (httpx.ConnectError, 502)])
def test_network_failure(client, upstream, failure, expected):
    requests, responses = upstream
    responses.append(failure(USER_KEY))
    response = analyze(client, config={"api_key": USER_KEY})
    assert response.status_code == expected and USER_KEY not in response.text
    assert len(requests) == 1


def test_response_format_fallback_once(client, upstream, result):
    requests, responses = upstream
    responses.extend(
        [
            httpx.Response(
                400, json={"error": {"param": "response_format", "code": "unsupported_parameter"}}
            ),
            completion(json.dumps(result)),
        ]
    )
    assert analyze(client, config={"api_key": USER_KEY}).status_code == 200
    assert len(requests) == 2
    first, second = [json.loads(request.content) for request in requests]
    assert first.pop("response_format") == {"type": "json_object"}
    assert first == second


def test_no_third_attempt_after_failed_fallback(client, upstream):
    requests, responses = upstream
    responses.extend(
        [
            httpx.Response(422, json={"error": {"message": "response_format is not supported"}}),
            httpx.Response(429, json={"error": {"message": "provider details"}}),
        ]
    )
    response = analyze(client, config={"api_key": USER_KEY})
    assert response.status_code == 429 and len(requests) == 2
    assert "provider details" not in response.text


def test_no_retry_for_another_parameter(client, upstream):
    requests, responses = upstream
    responses.append(httpx.Response(400, json={"error": {"message": "unsupported temperature"}}))
    assert analyze(client, config={"api_key": USER_KEY}).status_code == 502
    assert len(requests) == 1


@pytest.mark.parametrize("payload", [{"choices": []}, {"choices": [{}]}, {}])
def test_invalid_completion_envelope(client, upstream, payload):
    upstream[1].append(httpx.Response(200, json=payload))
    assert analyze(client, config={"api_key": USER_KEY}).status_code == 502


@pytest.mark.parametrize(
    "change",
    [
        lambda d: d["translation"]["lines"].pop(),
        lambda d: d["translation"]["lines"][1].update(index=1),
        lambda d: d["translation"]["lines"][0].update(translated=" "),
        lambda d: d["translation"]["lines"].reverse(),
        lambda d: d["rhyme_structure"]["sections"].reverse(),
        lambda d: d["rhyme_structure"]["sections"][0]["lines"][0].update(syllables=-1),
        lambda d: d["emotion"]["color_palette"][0].update(hex="invalid"),
        lambda d: d["emotion"]["curve"][0].update(intensity=101),
        lambda d: d["emotion"]["curve"].clear(),
    ],
)
def test_bad_model_data(client, upstream, result, change):
    change(result)
    result["meta"]["summary"] = "private model text"
    upstream[1].append(completion(json.dumps(result)))
    response = analyze(client, config={"api_key": USER_KEY})
    assert response.status_code == 502 and "private model text" not in response.text


def test_both_modules_cannot_substitute_different_lyrics(client, upstream, result):
    result["translation"]["lines"][0]["original"] = "Replaced"
    result["rhyme_structure"]["sections"][0]["lines"][0]["text"] = "Replaced"
    upstream[1].append(completion(json.dumps(result)))
    assert analyze(client, config={"api_key": USER_KEY}).status_code == 502


@pytest.mark.parametrize("content", ["", "not JSON", "null", "[]", '{"meta":42}'])
def test_empty_or_malformed_response(client, upstream, content):
    upstream[1].append(completion(content))
    assert analyze(client, config={"api_key": USER_KEY}).status_code == 502
