import httpx
import pytest
from fastapi.testclient import TestClient

from rskd.app import gateway


@pytest.fixture
def client():
    with TestClient(gateway.app) as test_client:
        yield test_client


def install_transport(monkeypatch, handler):
    transport = httpx.MockTransport(handler)

    upstream_client = httpx.AsyncClient(
        transport=transport,
        base_url="http://processing:8001",
    )

    monkeypatch.setattr(
        gateway.app.state,
        "client",
        upstream_client,
    )


def test_health_forwarding(client, monkeypatch):
    def handler(request):
        assert request.url.path == "/health"

        return httpx.Response(
            200,
            json={"status": "ok", "ready": False},
        )

    install_transport(monkeypatch, handler)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_job_status_forwarding(client, monkeypatch):
    def handler(request):
        assert request.url.path == "/jobs/example"

        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            stream=httpx.ByteStream(b'{"status": "queued"}'),
        )

    install_transport(monkeypatch, handler)

    response = client.get("/jobs/example")

    assert response.status_code == 200
    assert response.json()["status"] == "queued"


def test_upstream_unavailable(client, monkeypatch):
    def handler(request):
        raise httpx.ConnectError(
            "Connection failed",
            request=request,
        )

    install_transport(monkeypatch, handler)

    response = client.get("/health")

    assert response.status_code == 503



def test_track_summary_forwarding(client, monkeypatch):
    def handler(request):
        assert request.url.path == "/jobs/example"

        return httpx.Response(
            200,
            headers={"content-type": "application/json"},
            stream=httpx.ByteStream(
                b'{"status":"completed",'
                b'"tracks":[{"track_id":1,'
                b'"first_seen":0.0,"last_seen":5.5}]}'
            ),
        )

    install_transport(monkeypatch, handler)

    response = client.get("/track/example")

    assert response.status_code == 200

    assert response.json()["tracks"] == [
        {
            "track_id": 1,
            "first_seen": 0.0,
            "last_seen": 5.5,
        }
    ]
