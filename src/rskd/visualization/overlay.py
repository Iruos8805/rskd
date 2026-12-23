import cv2
import numpy as np

from rskd.geometry.bbox import BoundingBox
from rskd.tracking.result import TrackingResult


def scale_bbox(
    bbox: BoundingBox,
    scale_x: float,
    scale_y: float,
) -> BoundingBox:

    return BoundingBox(
        x=bbox.x * scale_x,
        y=bbox.y * scale_y,
        w=bbox.w * scale_x,
        h=bbox.h * scale_y,
    )

def track_color(
    track_id: int,
) -> tuple[int, int, int]:

    return (
        64 + (track_id * 37) % 192,
        64 + (track_id * 67) % 192,
        64 + (track_id * 97) % 192,
    )

def draw_track(
    frame: np.ndarray,
    result: TrackingResult,
    scale_x: float = 1.0,
    scale_y: float = 1.0,
) -> None:

    bbox = scale_bbox(
        result.bbox,
        scale_x,
        scale_y,
    )

    x1, y1, x2, y2 = bbox.xyxy

    x1 = round(x1)
    y1 = round(y1)
    x2 = round(x2)
    y2 = round(y2)

    color = track_color(result.track_id)

    cv2.rectangle(
        frame,
        (x1, y1),
        (x2, y2),
        color,
        thickness=2,
    )

    cv2.putText(
        frame,
        f"ID: {result.track_id}",
        (x1, max(15, y1 - 8)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        2,
        cv2.LINE_AA,
    )

def annotate_frame(
    frame: np.ndarray,
    frame_id: int,
    results: list[TrackingResult],
    scale_x: float = 1.0,
    scale_y: float = 1.0,
) -> None:

    for result in results:
        draw_track(
            frame,
            result,
            scale_x,
            scale_y,
        )

    cv2.putText(
        frame,
        f"Frame: {frame_id} | Tracks: {len(results)}",
        (10, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )