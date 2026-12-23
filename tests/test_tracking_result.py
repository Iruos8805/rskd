from dataclasses import FrozenInstanceError

import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.result import (
    TrackingResult,
    group_results_by_frame,
)
from rskd.tracking.track import Track


def test_tracking_result_from_track():
    detection = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    track = Track.from_detection(1, detection)

    result = TrackingResult.from_track(1, track)

    assert result.frame_id == 1
    assert result.track_id == 1
    assert result.bbox == detection.bbox


def test_tracking_result_preserves_history():
    detection = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    track = Track.from_detection(1, detection)

    result = TrackingResult.from_track(1, track)

    track.advance()

    track.update(
        Detection(
            2,
            BoundingBox(110, 200, 40, 80),
            0.9,
        )
    )

    assert result.frame_id == 1
    assert result.bbox.x == 100

    assert track.last_frame == 2
    assert track.bbox.x > 100


def test_tracking_result_is_immutable():
    result = TrackingResult(
        frame_id=1,
        track_id=1,
        bbox=BoundingBox(100, 200, 40, 80),
    )

    with pytest.raises(FrozenInstanceError):
        result.frame_id = 2

def test_group_results_by_frame():
    bbox = BoundingBox(100, 200, 40, 80)

    first = TrackingResult(1, 1, bbox)
    second = TrackingResult(1, 2, bbox)
    third = TrackingResult(3, 1, bbox)

    grouped = group_results_by_frame(
        (first, second, third)
    )

    assert grouped == {
        1: [first, second],
        3: [third],
    }

    assert grouped.get(2, []) == []


def test_group_empty_results():
    assert group_results_by_frame(()) == {}

