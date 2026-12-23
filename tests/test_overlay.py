import numpy as np

from rskd.geometry.bbox import BoundingBox
from rskd.tracking.result import TrackingResult
from rskd.visualization.overlay import (
    annotate_frame,
    draw_track,
    scale_bbox,
    track_color,
)


def test_scale_bbox():
    bbox = BoundingBox(100, 200, 40, 80)

    scaled = scale_bbox(bbox, 0.5, 0.5)

    assert scaled == BoundingBox(
        50, 100, 20, 40
    )

    assert bbox == BoundingBox(
        100, 200, 40, 80
    )

def test_scale_bbox_non_uniform():
    bbox = BoundingBox(100, 200, 40, 80)

    scaled = scale_bbox(bbox, 0.5, 0.25)

    assert scaled == BoundingBox(
        50, 50, 20, 20
    )

def test_track_color_is_deterministic():
    assert track_color(1) == track_color(1)

    assert track_color(1) != track_color(2)

def test_track_color_range():
    for track_id in range(1, 1001):
        color = track_color(track_id)

        assert len(color) == 3

        assert all(
            0 <= channel <= 255
            for channel in color
        )

def test_draw_track():
    frame = np.zeros(
        (300, 400, 3),
        dtype=np.uint8,
    )

    result = TrackingResult(
        frame_id=1,
        track_id=1,
        bbox=BoundingBox(100, 100, 40, 80),
    )

    draw_track(frame, result)

    assert np.count_nonzero(frame) > 0

    assert tuple(frame[100, 100]) == track_color(1)

    assert tuple(frame[140, 120]) == (0, 0, 0)


def test_annotate_empty_frame():
    frame = np.zeros(
        (300, 400, 3),
        dtype=np.uint8,
    )

    annotate_frame(
        frame=frame,
        frame_id=1,
        results=[],
    )

    assert np.count_nonzero(frame) > 0

