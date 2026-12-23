from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.track import Track


def test_track_creation():
    detection = Detection(
        frame_id=1,
        bbox=BoundingBox(100, 100, 40, 80),
        confidence=0.9,
    )

    track = Track.from_detection(1, detection)

    assert track.track_id == 1
    assert track.bbox == detection.bbox
    assert track.first_frame == 1
    assert track.last_frame == 1
    assert track.age == 1
    assert track.hits == 1
    assert track.time_since_update == 0


def test_track_advance():
    detection = Detection(
        1, BoundingBox(100, 100, 40, 80), 0.9
    )

    track = Track.from_detection(1, detection)

    track.advance()

    assert track.age == 2
    assert track.hits == 1
    assert track.time_since_update == 1
    assert track.last_frame == 1
    assert track.bbox == detection.bbox


def test_track_update():
    detection1 = Detection(
        1, BoundingBox(100, 100, 40, 80), 0.9
    )

    detection2 = Detection(
        2, BoundingBox(110, 100, 40, 80), 0.8
    )

    track = Track.from_detection(1, detection1)

    track.advance()
    track.update(detection2)

    assert track.track_id == 1
    assert track.bbox == detection2.bbox
    assert track.first_frame == 1
    assert track.last_frame == 2
    assert track.age == 2
    assert track.hits == 2
    assert track.time_since_update == 0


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