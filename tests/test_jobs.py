import pytest

from rskd.app.jobs import JobRegistry
from rskd.app.schemas import JobStatus


def test_create_job():
    registry = JobRegistry()

    job = registry.create()

    assert job.job_id
    assert job.status == JobStatus.QUEUED
    assert job.progress == 0.0


def test_unique_job_ids():
    registry = JobRegistry()

    first = registry.create()
    second = registry.create()

    assert first.job_id != second.job_id


def test_get_existing_job():
    registry = JobRegistry()
    job = registry.create()

    assert registry.get(job.job_id) == job


def test_get_unknown_job():
    registry = JobRegistry()

    assert registry.get("unknown") is None


def test_job_copy_is_independent():
    registry = JobRegistry()
    job = registry.create()

    job.progress = 50.0

    stored = registry.get(job.job_id)

    assert stored is not None
    assert stored.progress == 0.0


def test_job_completion():
    registry = JobRegistry()
    job = registry.create()

    registry.start(job.job_id)
    registry.update_progress(job.job_id, 50.0)

    stored = registry.get(job.job_id)

    assert stored.status == JobStatus.PROCESSING
    assert stored.progress == 50.0

    registry.complete(job.job_id, "/results/example")

    stored = registry.get(job.job_id)

    assert stored.status == JobStatus.COMPLETED
    assert stored.progress == 100.0
    assert stored.result_url == "/results/example"


def test_job_failure():
    registry = JobRegistry()
    job = registry.create()

    registry.start(job.job_id)
    registry.fail(job.job_id, "Processing failed")

    stored = registry.get(job.job_id)

    assert stored.status == JobStatus.FAILED
    assert stored.error == "Processing failed"


def test_invalid_transition():
    registry = JobRegistry()
    job = registry.create()

    with pytest.raises(ValueError):
        registry.complete(job.job_id, "/results/example")


def test_progress_cannot_decrease():
    registry = JobRegistry()
    job = registry.create()

    registry.start(job.job_id)
    registry.update_progress(job.job_id, 60.0)

    with pytest.raises(ValueError):
        registry.update_progress(job.job_id, 30.0)


def test_terminal_job_cannot_restart():
    registry = JobRegistry()
    job = registry.create()

    registry.start(job.job_id)
    registry.complete(job.job_id, "/results/example")

    with pytest.raises(ValueError):
        registry.start(job.job_id)


def test_invalid_progress():
    registry = JobRegistry()
    job = registry.create()

    registry.start(job.job_id)

    with pytest.raises(ValueError):
        registry.update_progress(job.job_id, 110.0)
