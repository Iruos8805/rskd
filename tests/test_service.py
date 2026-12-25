import pytest
from fastapi.testclient import TestClient

from rskd.app import service
from rskd.app.jobs import JobRegistry


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        service,
        "registry",
        JobRegistry(),
    )

    monkeypatch.setattr(
        service,
        "storage_root",
        tmp_path / "jobs",
    )

    with TestClient(service.app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["ready"] is False


def test_unknown_job(client):
    response = client.get("/jobs/unknown")

    assert response.status_code == 404


def test_missing_upload(client):
    response = client.post("/uploads")

    assert response.status_code == 422


def test_invalid_upload(client):
    response = client.post(
        "/uploads",
        files={
            "file": (
                "invalid.mp4",
                b"not a video",
                "video/mp4",
            ),
        },
    )

    assert response.status_code == 400


def test_valid_upload(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "validate_video",
        lambda path: None,
    )

    response = client.post(
        "/uploads",
        files={
            "file": (
                "example.mp4",
                b"example video content",
                "video/mp4",
            ),
        },
    )

    assert response.status_code == 202

    data = response.json()

    assert data["status"] == "queued"

    job_id = data["job_id"]

    service.app.state.worker.wait()

    status_response = client.get(f"/jobs/{job_id}")

    assert status_response.status_code == 200
    assert status_response.json()["status"] == "completed"
    assert status_response.json()["progress"] == 100.0
    assert status_response.json()["result_url"] == f"/results/{job_id}"

    output_path = service.storage_root / job_id / "result.video"
    assert output_path.read_bytes() == b"example video content"

    input_path = (
        service.storage_root
        / job_id
        / "input.video"
    )

    assert input_path.read_bytes() == b"example video content"


def test_worker_lifecycle():
    results = []

    with TestClient(service.app):
        worker = service.app.state.worker

        worker.submit(lambda: results.append("executed"))
        worker.wait()

        assert results == ["executed"]

    with pytest.raises(RuntimeError, match="not running"):
        worker.submit(lambda: None)


def test_worker_recreated_on_startup():
    with TestClient(service.app):
        first_worker = service.app.state.worker

    with TestClient(service.app):
        second_worker = service.app.state.worker

    assert first_worker is not second_worker


def test_result_unknown_job(client):
    response = client.get("/results/unknown")

    assert response.status_code == 404


def test_result_pending_job(client):
    job = service.registry.create()

    response = client.get(f"/results/{job.job_id}")

    assert response.status_code == 409


def test_result_missing_file(client):
    job = service.registry.create()

    service.registry.start(job.job_id)
    service.registry.complete(
        job.job_id,
        f"/results/{job.job_id}",
    )

    response = client.get(f"/results/{job.job_id}")

    assert response.status_code == 404


def test_result_download(client, monkeypatch):
    monkeypatch.setattr(
        service,
        "validate_video",
        lambda path: None,
    )

    content = b"example video content"

    response = client.post(
        "/uploads",
        files={
            "file": (
                "example.mp4",
                content,
                "video/mp4",
            ),
        },
    )

    assert response.status_code == 202

    job_id = response.json()["job_id"]

    service.app.state.worker.wait()

    result = client.get(f"/results/{job_id}")

    assert result.status_code == 200
    assert result.content == content
