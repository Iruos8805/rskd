from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from rskd.app import service
from rskd.app.jobs import JobRegistry
from rskd.app.schemas import (
    ProcessingResult,
    TrackSummaryResponse,
)


@pytest.fixture(autouse=True)
def mock_detector(monkeypatch):
    detector = Mock()

    monkeypatch.setattr(
        service,
        "ONNXPersonDetector",
        lambda **kwargs: detector,
    )

    return detector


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


@pytest.fixture
def mock_processor(monkeypatch, mock_detector):
    calls = []

    def fake_process(input_path, report_progress, detector):
        assert detector is mock_detector
        calls.append(input_path)

        report_progress(10.0)

        output_path = input_path.parent / "result.mp4"
        output_path.write_bytes(b"encoded video content")

        report_progress(90.0)

        return ProcessingResult(
            result_url=f"/results/{input_path.parent.name}",
            tracks=[
                TrackSummaryResponse(
                    track_id=1,
                    first_seen=0.0,
                    last_seen=5.5,
                )
            ],
        )

    monkeypatch.setattr(
        service,
        "process_video",
        fake_process,
    )

    return calls


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["ready"] is True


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


def test_valid_upload(client, monkeypatch, mock_processor):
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

    output_path = service.storage_root / job_id / "result.mp4"
    assert output_path.read_bytes() == b"encoded video content"

    input_path = service.storage_root / job_id / "input.video"

    assert input_path.read_bytes() == b"example video content"
    assert mock_processor == [input_path]

    assert status_response.json()["tracks"] == [
        {
            "track_id": 1,
            "first_seen": 0.0,
            "last_seen": 5.5,
        }
    ]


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


def test_result_download(client, monkeypatch, mock_processor):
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
    assert result.content == b"encoded video content"
    assert result.headers["content-type"] == "video/mp4"


def test_single_job_submission(client, monkeypatch, mock_processor):
    monkeypatch.setattr(
        service,
        "validate_video",
        lambda path: None,
    )

    worker = service.app.state.worker
    original_submit = worker.submit
    submissions = []

    def counted_submit(task):
        submissions.append(task)
        original_submit(task)

    monkeypatch.setattr(worker, "submit", counted_submit)

    response = client.post(
        "/track",
        files={
            "file": (
                "example.mp4",
                b"example video content",
                "video/mp4",
            ),
        },
    )

    assert response.status_code == 202

    worker.wait()

    assert len(submissions) == 1
    assert len(mock_processor) == 1
