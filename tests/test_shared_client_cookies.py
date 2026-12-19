import httpx
import pytest

from firefly_mcp import client as firefly_client

pytestmark = pytest.mark.anyio


async def test_shared_client_does_not_replay_cookies(monkeypatch):
    monkeypatch.setenv("FIREFLY_III_URL", "https://firefly.test")
    firefly_client.get_client.cache_clear()
    http = firefly_client.get_client()
    firefly_client.get_client.cache_clear()
    seen = []

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(request.headers.get("cookie"))
        return httpx.Response(200, json={}, headers={"set-cookie": "session=user-a; Path=/"})

    http._transport = httpx.MockTransport(handle)
    await http.get("/v1/about/user", headers={"Authorization": "Bearer a"})
    await http.get("/v1/about/user", headers={"Authorization": "Bearer b"})

    assert seen == [None, None]
