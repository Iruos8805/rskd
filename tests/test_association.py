import numpy as np
import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.association import build_cost_matrix


def test_cost_matrix_values():
    predicted_boxes = [
        BoundingBox(100, 100, 40, 80),
        BoundingBox(300, 100, 40, 80),
    ]

    detections = [
        Detection(2, BoundingBox(300, 100, 40, 80), 0.9),
        Detection(2, BoundingBox(110, 100, 40, 80), 0.8),
        Detection(2, BoundingBox(500, 100, 40, 80), 0.7),
    ]

    result = build_cost_matrix(predicted_boxes, detections)

    expected = np.array([
        [1.0, 0.4, 1.0],
        [0.0, 1.0, 1.0],
    ])

    assert result.shape == (2, 3)

    np.testing.assert_allclose(result, expected)


@pytest.mark.parametrize(
    "num_tracks, num_detections",
    [
        (0, 0),
        (0, 3),
        (3, 0),
        (2, 5),
        (5, 2),
    ],
)
def test_cost_matrix_shape(num_tracks, num_detections):
    bbox = BoundingBox(100, 100, 40, 80)

    predicted_boxes = [bbox] * num_tracks

    detections = [
        Detection(2, bbox, 0.9)
        for _ in range(num_detections)
    ]

    result = build_cost_matrix(predicted_boxes, detections)

    assert result.shape == (num_tracks, num_detections)


def test_cost_matrix_range():
    predicted_boxes = [
        BoundingBox(0, 0, 100, 100),
        BoundingBox(50, 50, 100, 100),
    ]

    detections = [
        Detection(2, BoundingBox(0, 0, 100, 100), 0.9),
        Detection(2, BoundingBox(500, 500, 100, 100), 0.8),
    ]

    result = build_cost_matrix(predicted_boxes, detections)

    assert np.all(result >= 0.0)
    assert np.all(result <= 1.0)