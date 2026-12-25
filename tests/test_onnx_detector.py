from unittest.mock import Mock

import numpy as np
import pytest

from rskd.detection.onnx import ONNXPersonDetector


@pytest.fixture
def detector():
    detector = ONNXPersonDetector.__new__(
        ONNXPersonDetector
    )
    detector.confidence_threshold = 0.5
    detector.input_name = "image_tensor:0"
    detector.session = Mock()

    return detector


def test_detect_filters_and_converts_boxes(detector):
    detector.session.run.return_value = [
        np.array([[
            [0.1, 0.2, 0.5, 0.6],
            [0.1, 0.2, 0.5, 0.6],
            [0.1, 0.2, 0.5, 0.6],
        ]]),
        np.array([[1, 3, 1]]),
        np.array([[0.9, 0.95, 0.2]]),
        np.array([3]),
    ]

    frame = np.zeros((100, 200, 3), dtype=np.uint8)

    detections = detector.detect(7, frame)

    assert len(detections) == 1

    detection = detections[0]

    assert detection.frame_id == 7
    assert detection.confidence == pytest.approx(0.9)
    assert detection.bbox.x == pytest.approx(40)
    assert detection.bbox.y == pytest.approx(10)
    assert detection.bbox.w == pytest.approx(80)
    assert detection.bbox.h == pytest.approx(40)


def test_detect_rejects_degenerate_boxes(detector):
    detector.session.run.return_value = [
        np.array([[[0.5, 0.2, 0.1, 0.6]]]),
        np.array([[1]]),
        np.array([[0.9]]),
        np.array([1]),
    ]

    frame = np.zeros((100, 200, 3), dtype=np.uint8)

    assert detector.detect(1, frame) == []


def test_detect_clips_boxes(detector):
    detector.session.run.return_value = [
        np.array([[[-0.1, -0.2, 1.1, 1.2]]]),
        np.array([[1]]),
        np.array([[0.9]]),
        np.array([1]),
    ]

    frame = np.zeros((100, 200, 3), dtype=np.uint8)

    detection = detector.detect(1, frame)[0]

    assert detection.bbox.x == 0
    assert detection.bbox.y == 0
    assert detection.bbox.w == 200
    assert detection.bbox.h == 100


def test_detect_handles_empty_results(detector):
    detector.session.run.return_value = [
        np.empty((1, 0, 4)),
        np.empty((1, 0)),
        np.empty((1, 0)),
        np.array([0]),
    ]

    frame = np.zeros((100, 200, 3), dtype=np.uint8)

    assert detector.detect(1, frame) == []
