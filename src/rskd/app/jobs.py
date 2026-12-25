from threading import Lock
from uuid import uuid4

from rskd.app.schemas import (
    JobResponse,
    JobStatus,
    TrackSummaryResponse,
)


class JobRegistry:
    def __init__(self):
        self._jobs: dict[str, JobResponse] = {}
        self._lock = Lock()

    def create(self) -> JobResponse:
        job = JobResponse(
            job_id=str(uuid4()),
            status=JobStatus.QUEUED,
        )

        with self._lock:
            self._jobs[job.job_id] = job

        return job.model_copy(deep=True)

    def get(self, job_id: str) -> JobResponse | None:
        with self._lock:
            job = self._jobs.get(job_id)

            if job is None:
                return None

            return job.model_copy(deep=True)

    def start(self, job_id: str) -> None:
        with self._lock:
            job = self._jobs[job_id]

            if job.status != JobStatus.QUEUED:
                raise ValueError("Job must be queued")

            job.status = JobStatus.PROCESSING

    def update_progress(
        self,
        job_id: str,
        progress: float,
    ) -> None:
        with self._lock:
            job = self._jobs[job_id]

            if job.status != JobStatus.PROCESSING:
                raise ValueError("Job must be processing")

            if not job.progress <= progress <= 100.0:
                raise ValueError("Invalid progress")

            job.progress = progress

    def complete(
        self,
        job_id: str,
        result_url: str,
        tracks: list[TrackSummaryResponse] | None = None,
    ) -> None:
        with self._lock:
            job = self._jobs[job_id]

            if job.status != JobStatus.PROCESSING:
                raise ValueError("Job must be processing")

            job.status = JobStatus.COMPLETED
            job.progress = 100.0
            job.result_url = result_url

            job.tracks = [
                track.model_copy(deep=True)
                for track in (tracks or [])
            ]

    def fail(self, job_id: str, error: str) -> None:
        with self._lock:
            job = self._jobs[job_id]

            if job.status not in (
                JobStatus.QUEUED,
                JobStatus.PROCESSING,
            ):
                raise ValueError("Job is already terminal")

            job.status = JobStatus.FAILED
            job.error = error
