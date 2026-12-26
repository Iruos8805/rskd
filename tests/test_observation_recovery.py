import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.track import Track
from rskd.tracking.tracker import Tracker


def make_detection(
    frame: int,
    x: float = 100.0,
) -> Detection:
    return Detection(
        frame_id=frame,
        bbox=BoundingBox(x, 200, 40, 80),
        confidence=0.9,
    )


def test_last_observation_survives_prediction():
    detection = make_detection(1)

    track = Track.from_detection(1, detection)

    track.kalman.x[4] = 10.0
    track.advance()

    assert track.bbox != detection.bbox
    assert track.last_observed_bbox == detection.bbox


def test_last_observation_updates_on_detection():
    track = Track.from_detection(
        1, make_detection(1)
    )

    track.advance()

    detection = make_detection(2, x=110)
    track.update(detection)

    assert track.last_observed_bbox == detection.bbox


@pytest.mark.parametrize(
    "recovery_gap, expected_id",
    [
        (0, 2),
        (5, 1),
    ],
)
def test_recovery_after_prediction_drift(
    recovery_gap,
    expected_id,
):
    tracker = Tracker(
        min_hits=1,
        recovery_max_gap=recovery_gap,
    )

    tracker.update([make_detection(1)])

    # Simulate an inaccurate motion estimate.
    tracker.tracks[0].kalman.x[4] = 100.0

    tracker.update([])

    outputs = tracker.update([
        make_detection(3)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == expected_id


def test_recovery_respects_gap_limit():
    tracker = Tracker(
        min_hits=1,
        recovery_max_gap=1,
    )

    tracker.update([make_detection(1)])

    tracker.tracks[0].kalman.x[4] = 100.0

    tracker.update([])
    tracker.update([])

    outputs = tracker.update([
        make_detection(4)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 2


def test_recovery_rejects_distant_detection():
    tracker = Tracker(
        min_hits=1,
        recovery_max_gap=5,
    )

    tracker.update([make_detection(1)])

    tracker.update([])

    outputs = tracker.update([
        make_detection(3, x=500)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 2


def test_recovery_does_not_duplicate_primary_match():
    tracker = Tracker(
        min_hits=1,
        recovery_max_gap=5,
    )

    tracker.update([
        make_detection(1, x=100),
        make_detection(1, x=300),
    ])

    tracker.tracks[0].kalman.x[4] = 1000.0

    tracker.update([])

    outputs = tracker.update([
        make_detection(3, x=300),
        make_detection(3, x=100),
    ])

    assert len(outputs) == 2
    assert {t.track_id for t in outputs} == {1, 2}
    assert tracker.next_track_id == 3


@pytest.mark.parametrize(
    "kwargs",
    [
        {"recovery_max_gap": -1},
        {"recovery_max_gap": 31},
        {"recovery_min_iou": 0},
        {"recovery_min_iou": 1.1},
    ],
)
def test_invalid_recovery_configuration(kwargs):
    with pytest.raises(ValueError):
        Tracker(**kwargs)
