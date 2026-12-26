from pathlib import Path

from rskd.app.execution import ProgressCallback
from rskd.app.schemas import (
    ProcessingResult,
    TrackSummaryResponse,
)
from rskd.detection.base import Detector
from rskd.video.encoding import encode_for_browser
from rskd.video.pipeline import track_video


def process_video(
    input_path: Path,
    report_progress: ProgressCallback,
    detector: Detector,
) -> ProcessingResult:

    report_progress(5.0)

    annotated_path = input_path.parent / "annotated.mp4"
    output_path = input_path.parent / "result.mp4"

    def report_tracking_progress(progress: float) -> None:
        report_progress(5.0 + 0.85 * progress)

    try:
        result = track_video(
            input_path=input_path,
            output_path=annotated_path,
            detector=detector,
            report_progress=report_tracking_progress,
            min_iou=0.3,
            min_hits=3,
            max_age=30,
            max_prediction_gap=1,
            recovery_max_gap=10,
            recovery_min_iou=0.5,
        )

        encode_for_browser(
            annotated_path,
            output_path,
        )

        report_progress(99.0)

        return ProcessingResult(
            result_url=f"/results/{input_path.parent.name}",
            tracks=[
                TrackSummaryResponse(
                    track_id=track.track_id,
                    first_seen=track.first_seen,
                    last_seen=track.last_seen,
                )
                for track in result.tracks
            ],
        )

    finally:
        annotated_path.unlink(missing_ok=True)
