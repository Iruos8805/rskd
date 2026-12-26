from dataclasses import dataclass, field

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.kalman import KalmanFilter


@dataclass
class Track:
    track_id: int
    bbox: BoundingBox
    first_frame: int
    last_frame: int

    last_observed_bbox: BoundingBox = field(init=False)

    age: int = 1
    hits: int = 1
    time_since_update: int = 0

    kalman: KalmanFilter = field(
        default_factory=KalmanFilter,
        init=False,
        repr=False,
        compare=False,
    )

    def __post_init__(self) -> None:
        self.kalman.initialize(self.bbox)
        self.last_observed_bbox = self.bbox

    @classmethod
    def from_detection(
        cls,
        track_id: int,
        detection: Detection,
    ) -> "Track":
        return cls(
            track_id=track_id,
            bbox=detection.bbox,
            first_frame=detection.frame_id,
            last_frame=detection.frame_id,
        )

    def advance(self, dt: float = 1.0) -> None:
        self.bbox = self.kalman.predict(dt)

        self.age += 1
        self.time_since_update += 1

    def update(self, detection: Detection) -> None:
        self.bbox = self.kalman.update(detection.bbox)
        self.last_observed_bbox = detection.bbox

        self.last_frame = detection.frame_id
        self.hits += 1
        self.time_since_update = 0

    def is_confirmed(self, min_hits: int) -> bool:
        return self.hits >= min_hits

    def is_expired(
        self,
        max_age: int,
        min_hits: int,
    ) -> bool:
        if not self.is_confirmed(min_hits):
            return self.time_since_update > 0

        return self.time_since_update > max_age

    def should_output(
        self,
        min_hits: int,
        max_prediction_gap: int = 0,
    ) -> bool:
        return (
            self.is_confirmed(min_hits)
            and self.time_since_update <= max_prediction_gap
        )