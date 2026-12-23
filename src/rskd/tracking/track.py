from dataclasses import dataclass

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox


@dataclass
class Track:
    track_id: int
    bbox: BoundingBox
    first_frame: int
    last_frame: int

    age: int = 1
    hits: int = 1
    time_since_update: int = 0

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

    def advance(self) -> None:
        self.age += 1
        self.time_since_update += 1

    def update(self, detection: Detection) -> None:
        self.bbox = detection.bbox
        self.last_frame = detection.frame_id
        self.hits += 1
        self.time_since_update = 0