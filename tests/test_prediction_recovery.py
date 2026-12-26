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


@pytest.mark.parametrize(
    "hits, missed, gap, expected",
    [
        (1, 0, 2, False),
        (2, 1, 2, False),
        (3, 0, 2, True),
        (3, 1, 2, True),
        (3, 2, 2, True),
        (3, 3, 2, False),
        (3, 1, 0, False),
    ],
)
def test_prediction_output_eligibility(
    hits,
    missed,
    gap,
    expected,
):
    track = Track.from_detection(
        1, make_detection(1)
    )

    track.hits = hits
    track.time_since_update = missed

    assert track.should_output(
        min_hits=3,
        max_prediction_gap=gap,
    ) == expected


def test_prediction_gap_and_identity_recovery():
    tracker = Tracker(
        min_hits=3,
        max_age=10,
        max_prediction_gap=2,
    )

    for frame in range(1, 4):
        tracker.update([
            make_detection(frame)
        ])

    for gap in range(1, 3):
        outputs = tracker.update([])

        assert len(outputs) == 1
        assert outputs[0].track_id == 1
        assert outputs[0].time_since_update == gap
        assert outputs[0].last_frame == 3
        assert outputs[0].hits == 3

    # Prediction window exceeded.
    assert tracker.update([]) == []

    # Track remains alive internally.
    assert len(tracker.tracks) == 1

    # Reappearance preserves the original ID.
    outputs = tracker.update([
        make_detection(7)
    ])

    assert len(outputs) == 1
    assert outputs[0].track_id == 1
    assert outputs[0].last_frame == 7
    assert outputs[0].hits == 4
    assert outputs[0].time_since_update == 0


def test_prediction_follows_motion():
    tracker = Tracker(
        min_hits=3,
        max_prediction_gap=2,
    )

    for frame in range(1, 6):
        outputs = tracker.update([
            make_detection(
                frame,
                x=100 + frame * 5,
            )
        ])

    last_x = outputs[0].bbox.x

    outputs = tracker.update([])

    assert len(outputs) == 1
    assert outputs[0].bbox.x > last_x
    assert outputs[0].track_id == 1


def test_tentative_tracks_do_not_predict():
    tracker = Tracker(
        min_hits=3,
        max_prediction_gap=5,
    )

    tracker.update([make_detection(1)])

    assert tracker.update([]) == []
    assert tracker.tracks == []


@pytest.mark.parametrize("gap", [-1, 31])
def test_invalid_prediction_gap(gap):
    with pytest.raises(ValueError):
        Tracker(
            max_age=30,
            max_prediction_gap=gap,
        )


def test_sequence_prediction_output():
    from rskd.tracking.runner import run_sequence

    detections = {
        frame: [make_detection(frame)]
        for frame in [1, 2, 3, 7]
    }

    baseline = run_sequence(
        detections=detections,
        num_frames=7,
        max_prediction_gap=0,
    )

    improved = run_sequence(
        detections=detections,
        num_frames=7,
        max_prediction_gap=2,
    )

    assert [
        result.frame_id
        for result in baseline.results
    ] == [3, 7]

    assert [
        result.frame_id
        for result in improved.results
    ] == [3, 4, 5, 7]

    assert all(
        result.track_id == 1
        for result in improved.results
    )

    assert baseline.num_track_ids == improved.num_track_ids
    assert baseline.num_detections == improved.num_detections
