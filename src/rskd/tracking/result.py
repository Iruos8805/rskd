from dataclasses import dataclass

from rskd.geometry.bbox import BoundingBox
from rskd.tracking.track import Track


@dataclass(frozen=True)
class TrackingResult:
    frame_id: int
    track_id: int
    bbox: BoundingBox

    @classmethod
    def from_track(
        cls,
        frame_id: int,
        track: Track,
    ) -> "TrackingResult":
        return cls(
            frame_id=frame_id,
            track_id=track.track_id,
            bbox=track.bbox,
        )