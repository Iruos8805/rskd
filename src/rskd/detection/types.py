from dataclasses import dataclass

from rskd.geometry.bbox import BoundingBox


@dataclass(frozen=True)
class Detection:
    frame_id: int
    bbox: BoundingBox
    confidence: float