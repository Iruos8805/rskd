import logging
from collections.abc import Callable

from rskd.app.jobs import JobRegistry
from rskd.app.schemas import ProcessingResult

logger = logging.getLogger(__name__)

ProgressCallback = Callable[[float], None]
Processor = Callable[
    [ProgressCallback],
    ProcessingResult | str,
]


def execute_job(
    registry: JobRegistry,
    job_id: str,
    processor: Processor,
) -> None:
    registry.start(job_id)

    def report_progress(progress: float) -> None:
        registry.update_progress(job_id, progress)

    try:
        result = processor(report_progress)

        if isinstance(result, str):
            registry.complete(job_id, result)
        else:
            registry.complete(
                job_id,
                result.result_url,
                result.tracks,
            )

    except Exception:
        logger.exception("Job %s failed", job_id)
        registry.fail(job_id, "Processing failed")
