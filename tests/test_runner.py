import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.runner import SequenceResult, run_sequence


def make_detection(
    frame: int,
    x: float = 100.0,
) -> Detection:
    return Detection(
        frame_id=frame,
        bbox=BoundingBox(x, 200, 40, 80),
        confidence=0.9,
    )

def test_run_sequence_statistics():
    detections = {
        1: [make_detection(1)],
        2: [make_detection(2)],
        3: [make_detection(3)],
    }

    sequence = run_sequence(
        detections=detections,
        num_frames=3,
        min_hits=1,
    )

    assert sequence.num_frames == 3
    assert sequence.num_detections == 3
    assert sequence.num_track_ids == 1
    assert len(sequence.results) == 3

    assert sequence.elapsed_seconds > 0
    assert sequence.fps > 0
    assert isinstance(sequence.results, tuple)

def test_run_sequence_confirmation():
    detections = {
        frame: [make_detection(frame)]
        for frame in range(1, 6)
    }

    sequence = run_sequence(
        detections=detections,
        num_frames=5,
        min_hits=3,
    )

    assert len(sequence.results) == 3

    assert [
        result.frame_id
        for result in sequence.results
    ] == [3, 4, 5]

def test_run_sequence_processes_missing_frames():
    detections = {
        1: [make_detection(1)],
        5: [make_detection(5)],
    }

    sequence = run_sequence(
        detections=detections,
        num_frames=5,
        min_hits=1,
        max_age=2,
    )

    assert sequence.num_frames == 5
    assert sequence.num_detections == 2
    assert sequence.num_track_ids == 2

    assert [
        result.track_id
        for result in sequence.results
    ] == [1, 2]

    assert [
        result.frame_id
        for result in sequence.results
    ] == [1, 5]

def test_run_sequence_is_independent():
    detections = {
        1: [make_detection(1)]
    }

    first = run_sequence(
        detections,
        num_frames=1,
        min_hits=1,
    )

    second = run_sequence(
        detections,
        num_frames=1,
        min_hits=1,
    )

    assert first.results[0].track_id == 1
    assert second.results[0].track_id == 1

    assert first.results == second.results


def test_run_sequence_without_detections():
    sequence = run_sequence(
        detections={},
        num_frames=10,
    )

    assert sequence.num_frames == 10
    assert sequence.num_detections == 0
    assert sequence.num_track_ids == 0
    assert sequence.results == ()


@pytest.mark.parametrize(
    "num_frames",
    [0, -1],
)
def test_run_sequence_invalid_length(num_frames):
    with pytest.raises(ValueError):
        run_sequence(
            detections={},
            num_frames=num_frames,
        )


def test_sequence_result_fps():
    sequence = SequenceResult(
        results=(),
        num_frames=600,
        num_detections=0,
        num_track_ids=0,
        elapsed_seconds=3.0,
    )

    assert sequence.fps == pytest.approx(200.0)


def test_sequence_result_zero_elapsed():
    sequence = SequenceResult(
        results=(),
        num_frames=600,
        num_detections=0,
        num_track_ids=0,
        elapsed_seconds=0.0,
    )

    assert sequence.fps == 0.0


