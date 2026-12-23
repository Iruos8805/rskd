import numpy as np
import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.track import Track


def test_track_creation():
    detection = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    track = Track.from_detection(7, detection)

    assert track.track_id == 7
    assert track.bbox == detection.bbox
    assert track.first_frame == 1
    assert track.last_frame == 1
    assert track.age == 1
    assert track.hits == 1
    assert track.time_since_update == 0

    np.testing.assert_allclose(
        track.kalman.x,
        [120, 240, 40, 80, 0, 0, 0, 0],
    )

def test_track_recovery_after_missed_detections():
    detection1 = Detection(
        1, BoundingBox(100, 100, 40, 80), 0.9
    )

    detection4 = Detection(
        4, BoundingBox(130, 100, 40, 80), 0.8
    )

    track = Track.from_detection(1, detection1)

    track.advance()
    track.advance()

    assert track.time_since_update == 2

    track.advance()
    track.update(detection4)

    assert track.track_id == 1
    assert track.age == 4
    assert track.hits == 2
    assert track.first_frame == 1
    assert track.last_frame == 4
    assert track.time_since_update == 0

def test_tracks_have_independent_filters():
    detection = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    track1 = Track.from_detection(1, detection)
    track2 = Track.from_detection(2, detection)

    assert track1.kalman is not track2.kalman

    track1.kalman.x[4] = 10.0

    assert track2.kalman.x[4] == 0.0

def test_track_advance():
    detection = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    track = Track.from_detection(1, detection)

    track.kalman.x[4] = 5.0

    track.advance()

    assert track.bbox.x == pytest.approx(105.0)
    assert track.age == 2
    assert track.hits == 1
    assert track.last_frame == 1
    assert track.time_since_update == 1

def test_track_update():
    detection1 = Detection(
        1,
        BoundingBox(100, 200, 40, 80),
        0.9,
    )

    detection2 = Detection(
        2,
        BoundingBox(110, 200, 40, 80),
        0.9,
    )

    track = Track.from_detection(1, detection1)

    track.advance()
    predicted_x = track.bbox.x

    track.update(detection2)

    assert predicted_x < track.bbox.x
    assert track.bbox.x < detection2.bbox.x

    assert track.bbox == track.kalman.to_bbox()

    assert track.kalman.x[4] > 0

    assert track.age == 2
    assert track.hits == 2
    assert track.first_frame == 1
    assert track.last_frame == 2
    assert track.time_since_update == 0

def test_track_confirmation():
    bbox = BoundingBox(100, 200, 40, 80)

    track = Track.from_detection(
        1,
        Detection(1, bbox, 0.9),
    )

    assert not track.is_confirmed(min_hits=3)

    track.advance()
    track.update(Detection(2, bbox, 0.9))

    assert not track.is_confirmed(min_hits=3)

    track.advance()
    track.update(Detection(3, bbox, 0.9))

    assert track.is_confirmed(min_hits=3)

def test_tentative_track_expires_after_miss():
    bbox = BoundingBox(100, 200, 40, 80)

    track = Track.from_detection(
        1,
        Detection(1, bbox, 0.9),
    )

    assert not track.is_expired(
        max_age=30,
        min_hits=3,
    )

    track.advance()

    assert track.is_expired(
        max_age=30,
        min_hits=3,
    )

def test_confirmed_track_expiration():
    bbox = BoundingBox(100, 200, 40, 80)

    track = Track.from_detection(
        1,
        Detection(1, bbox, 0.9),
    )

    for frame in range(2, 4):
        track.advance()
        track.update(Detection(frame, bbox, 0.9))

    assert track.is_confirmed(min_hits=3)

    for _ in range(2):
        track.advance()

        assert not track.is_expired(
            max_age=2,
            min_hits=3,
        )

    track.advance()

    assert track.is_expired(
        max_age=2,
        min_hits=3,
    )

def test_track_recovery():
    bbox = BoundingBox(100, 200, 40, 80)

    track = Track.from_detection(
        7,
        Detection(1, bbox, 0.9),
    )

    for frame in range(2, 4):
        track.advance()
        track.update(Detection(frame, bbox, 0.9))

    track.advance()  # Frame 4: missing
    track.advance()  # Frame 5: missing

    assert track.time_since_update == 2
    assert track.last_frame == 3
    assert not track.should_output(min_hits=3)

    track.advance()  # Frame 6: prediction
    track.update(Detection(6, bbox, 0.9))

    assert track.track_id == 7
    assert track.first_frame == 1
    assert track.last_frame == 6
    assert track.age == 6
    assert track.hits == 4
    assert track.time_since_update == 0
    assert track.should_output(min_hits=3)

@pytest.mark.parametrize(
    "hits, missed, expected",
    [
        (1, 0, False),
        (2, 0, False),
        (3, 0, True),
        (5, 0, True),
        (3, 1, False),
        (5, 10, False),
    ],
)
def test_track_output_eligibility(
    hits,
    missed,
    expected,
):
    bbox = BoundingBox(100, 200, 40, 80)

    track = Track.from_detection(
        1,
        Detection(1, bbox, 0.9),
    )

    track.hits = hits
    track.time_since_update = missed

    assert track.should_output(
        min_hits=3
    ) == expected

