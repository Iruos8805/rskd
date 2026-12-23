import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.tracker import Tracker


def make_detection(
    frame: int,
    x: float = 100.0,
    y: float = 200.0,
) -> Detection:
    return Detection(
        frame_id=frame,
        bbox=BoundingBox(
            x=x,
            y=y,
            w=40.0,
            h=80.0,
        ),
        confidence=0.9,
    )

def test_tracker_empty_scene():
    tracker = Tracker()

    outputs = tracker.update([])

    assert outputs == []
    assert tracker.tracks == []
    assert tracker.next_track_id == 1

def test_tracker_creates_new_tracks():
    tracker = Tracker(min_hits=1)

    detections = [
        make_detection(1, x=100),
        make_detection(1, x=300),
    ]

    outputs = tracker.update(detections)

    assert len(tracker.tracks) == 2
    assert len(outputs) == 2

    assert [t.track_id for t in outputs] == [1, 2]
    assert tracker.next_track_id == 3

def test_tracker_confirmation():
    tracker = Tracker(min_hits=3)

    for frame in range(1, 3):
        outputs = tracker.update([
            make_detection(frame)
        ])

        assert outputs == []
        assert len(tracker.tracks) == 1

    outputs = tracker.update([
        make_detection(3)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 1
    assert outputs[0].hits == 3

def test_tracker_preserves_moving_identity():
    tracker = Tracker(min_hits=1)

    for frame in range(1, 11):
        x = 100 + (frame - 1) * 5

        outputs = tracker.update([
            make_detection(frame, x=x)
        ])

        assert len(outputs) == 1
        assert outputs[0].track_id == 1
        assert outputs[0].hits == frame

    assert tracker.next_track_id == 2

def test_tracker_handles_detection_order_changes():
    tracker = Tracker(min_hits=1)

    tracker.update([
        make_detection(1, x=100),
        make_detection(1, x=300),
    ])

    outputs = tracker.update([
        make_detection(2, x=295),
        make_detection(2, x=105),
    ])

    tracks_by_id = {
        track.track_id: track
        for track in outputs
    }

    assert len(outputs) == 2

    assert tracks_by_id[1].bbox.x == pytest.approx(
        105, abs=1.0
    )

    assert tracks_by_id[2].bbox.x == pytest.approx(
        295, abs=1.0
    )

    assert tracker.next_track_id == 3

def test_tracker_recovers_missing_pedestrian():
    tracker = Tracker(
        min_hits=1,
        max_age=2,
    )

    tracker.update([
        make_detection(1)
    ])

    for _ in range(2):
        outputs = tracker.update([])

        assert outputs == []
        assert len(tracker.tracks) == 1
        assert tracker.tracks[0].track_id == 1

    outputs = tracker.update([
        make_detection(4)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 1
    assert outputs[0].time_since_update == 0
    assert outputs[0].first_frame == 1
    assert outputs[0].last_frame == 4
    assert outputs[0].hits == 2

def test_tracker_expiration_and_new_identity():
    tracker = Tracker(
        min_hits=1,
        max_age=2,
    )

    tracker.update([
        make_detection(1)
    ])

    for _ in range(3):
        tracker.update([])

    assert tracker.tracks == []

    outputs = tracker.update([
        make_detection(5)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 2
    assert tracker.next_track_id == 3

def test_tracker_removes_unconfirmed_track():
    tracker = Tracker(
        min_hits=3,
        max_age=30,
    )

    tracker.update([
        make_detection(1)
    ])

    assert len(tracker.tracks) == 1

    outputs = tracker.update([])

    assert outputs == []
    assert tracker.tracks == []

def test_tracker_rejects_distant_detection():
    tracker = Tracker(
        min_iou=0.3,
        min_hits=1,
        max_age=2,
    )

    tracker.update([
        make_detection(1, x=100)
    ])

    outputs = tracker.update([
        make_detection(2, x=500)
    ])

    assert len(tracker.tracks) == 2
    assert len(outputs) == 1

    assert outputs[0].track_id == 2

    assert tracker.tracks[0].track_id == 1
    assert tracker.tracks[0].time_since_update == 1

@pytest.mark.parametrize(
    "kwargs",
    [
        {"min_iou": -0.1},
        {"min_iou": 1.1},
        {"min_iou": float("nan")},
        {"min_hits": 0},
        {"max_age": -1},
    ],
)
def test_tracker_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        Tracker(**kwargs)

