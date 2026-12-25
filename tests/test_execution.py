from rskd.app.execution import execute_job
from rskd.app.jobs import JobRegistry
from rskd.app.schemas import (
    JobStatus,
    ProcessingResult,
    TrackSummaryResponse,
)


def test_successful_execution():
    registry = JobRegistry()
    job = registry.create()

    def processor(report_progress):
        report_progress(50.0)
        return "/results/example"

    execute_job(registry, job.job_id, processor)

    result = registry.get(job.job_id)

    assert result.status == JobStatus.COMPLETED
    assert result.progress == 100.0
    assert result.result_url == "/results/example"


def test_progress_reporting():
    registry = JobRegistry()
    job = registry.create()

    def processor(report_progress):
        report_progress(25.0)

        current = registry.get(job.job_id)

        assert current.status == JobStatus.PROCESSING
        assert current.progress == 25.0

        return "/results/example"

    execute_job(registry, job.job_id, processor)

    assert registry.get(job.job_id).status == JobStatus.COMPLETED


def test_failed_execution():
    registry = JobRegistry()
    job = registry.create()

    def processor(report_progress):
        report_progress(30.0)
        raise RuntimeError("Example internal error")

    execute_job(registry, job.job_id, processor)

    result = registry.get(job.job_id)

    assert result.status == JobStatus.FAILED
    assert result.progress == 30.0
    assert result.error == "Processing failed"
    assert result.result_url is None



def test_structured_processing_result():
    registry = JobRegistry()
    job = registry.create()

    def processor(report_progress):
        report_progress(75.0)

        return ProcessingResult(
            result_url="/results/example",
            tracks=[
                TrackSummaryResponse(
                    track_id=1,
                    first_seen=0.0,
                    last_seen=5.5,
                )
            ],
        )

    execute_job(registry, job.job_id, processor)

    result = registry.get(job.job_id)

    assert result.status == JobStatus.COMPLETED
    assert result.progress == 100.0
    assert result.result_url == "/results/example"
    assert len(result.tracks) == 1
    assert result.tracks[0].track_id == 1
    assert result.tracks[0].first_seen == 0.0
    assert result.tracks[0].last_seen == 5.5
