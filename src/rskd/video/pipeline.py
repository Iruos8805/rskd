from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from rskd.detection.base import Detector
from rskd.tracking.result import TrackingResult
from rskd.tracking.tracker import Tracker
from rskd.video.metadata import load_video_info
from rskd.video.reader import read_frames
from rskd.video.writer import open_video_writer
from rskd.visualization.overlay import annotate_frame


@dataclass(frozen=True)
class TrackSummary:
    track_id: int
    first_seen: float
    last_seen: float


@dataclass(frozen=True)
class VideoTrackingResult:
    frames_processed: int
    tracks: tuple[TrackSummary, ...]


def track_video(
    input_path: Path,
    output_path: Path,
    detector: Detector,
    report_progress: Callable[[float], None],
    min_iou: float = 0.3,
    min_hits: int = 3,
    max_age: int = 30,
    max_prediction_gap: int = 0,
    recovery_max_gap: int = 0,
    recovery_min_iou: float = 0.3,
) -> VideoTrackingResult:

    if input_path.resolve() == output_path.resolve():
        raise ValueError(
            "Input and output paths must be different"
        )

    info = load_video_info(input_path)

    tracker = Tracker(
        min_iou=min_iou,
        min_hits=min_hits,
        max_age=max_age,
        max_prediction_gap=max_prediction_gap,
        recovery_max_gap=recovery_max_gap,
        recovery_min_iou=recovery_min_iou,
    )

    summaries: dict[int, TrackSummary] = {}
    frames_processed = 0

    report_progress(0.0)

    with (
        open_video_writer(
            path=output_path,
            fps=info.fps,
            width=info.width,
            height=info.height,
        ) as writer,
        closing(read_frames(input_path)) as frames,
    ):
        for frame_id, frame in frames:
            detections = detector.detect(frame_id, frame)

            tracks = tracker.update(detections)

            results = [
                TrackingResult.from_track(frame_id, track)
                for track in tracks
            ]

            for track in tracks:
                summaries[track.track_id] = TrackSummary(
                    track_id=track.track_id,
                    first_seen=(track.first_frame - 1) / info.fps,
                    last_seen=(track.last_frame - 1) / info.fps,
                )

            annotate_frame(
                frame=frame,
                frame_id=frame_id,
                results=results,
            )

            writer.write(frame)

            frames_processed += 1

            report_progress(
                min(
                    100.0,
                    100.0 * frames_processed / info.num_frames,
                )
            )

    if frames_processed != info.num_frames:
        raise ValueError(
            "Unexpected number of decoded frames"
        )

    return VideoTrackingResult(
        frames_processed=frames_processed,
        tracks=tuple(
            summaries[key] for key in sorted(summaries)
        ),
    )
