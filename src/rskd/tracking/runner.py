from dataclasses import dataclass
from time import perf_counter

from rskd.detection.types import Detection
from rskd.tracking.result import TrackingResult
from rskd.tracking.tracker import Tracker


@dataclass(frozen=True)
class SequenceResult:
    results: tuple[TrackingResult, ...]
    num_frames: int
    num_detections: int
    num_track_ids: int
    elapsed_seconds: float

    @property
    def fps(self) -> float:
        if self.elapsed_seconds <= 0:
            return 0.0

        return self.num_frames / self.elapsed_seconds

def run_sequence(
    detections: dict[int, list[Detection]],
    num_frames: int,
    min_iou: float = 0.3,
    min_hits: int = 3,
    max_age: int = 30,
    max_prediction_gap: int = 0,
    recovery_max_gap: int = 0,
    recovery_min_iou: float = 0.3,
) -> SequenceResult:

    if num_frames < 1:
        raise ValueError(
            "num_frames must be at least 1"
        )

    tracker = Tracker(
        min_iou=min_iou,
        min_hits=min_hits,
        max_age=max_age,
        max_prediction_gap=max_prediction_gap,
        recovery_max_gap=recovery_max_gap,
        recovery_min_iou=recovery_min_iou,
    )

    results: list[TrackingResult] = []
    num_detections = 0

    start = perf_counter()

    for frame in range(1, num_frames + 1):

        frame_detections = detections.get(frame, [])

        num_detections += len(frame_detections)

        outputs = tracker.update(frame_detections)

        for track in outputs:
            result = TrackingResult.from_track(
                frame,
                track,
            )

            results.append(result)

    elapsed = perf_counter() - start

    return SequenceResult(
        results=tuple(results),
        num_frames=num_frames,
        num_detections=num_detections,
        num_track_ids=tracker.next_track_id - 1,
        elapsed_seconds=elapsed,
    )