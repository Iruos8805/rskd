import logging
from collections.abc import Callable

from rskd.app.jobs import JobRegistry

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[float], None]
Processor = Callable[[ProgressCallback], str]


def execute_job(
    registry: JobRegistry,
    job_id: str,
    processor: Processor,
) -> None:
    registry.start(job_id)

    def report_progress(progress: float) -> None:
        registry.update_progress(job_id, progress)

    try:
        result_url = processor(report_progress)
        registry.complete(job_id, result_url)

    except Exception:
        logger.exception("Job %s failed", job_id)
        registry.fail(job_id, "Processing failed")
