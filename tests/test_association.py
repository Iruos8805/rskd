import numpy as np
import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.association import (
    assign_detections,
    build_cost_matrix,
)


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

def test_assignment_correct_matches():
    cost_matrix = np.array([
        [1.0, 0.4, 1.0],
        [0.0, 1.0, 1.0],
    ])

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == [(0, 1), (1, 0)]
    assert unmatched_tracks == []
    assert unmatched_detections == [2]

def test_assignment_rejects_invalid_matches():
    cost_matrix = np.array([
        [0.1, 1.0],
        [1.0, 1.0],
    ])

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == [(0, 0)]
    assert unmatched_tracks == [1]
    assert unmatched_detections == [1]

def test_gating_preserves_valid_matches():
    cost_matrix = np.array([
        [0.1, 0.6],
        [0.6, 0.8],
    ])

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == [(0, 1), (1, 0)]
    assert unmatched_tracks == []
    assert unmatched_detections == []

def test_assignment_all_invalid():
    cost_matrix = np.ones((2, 3))

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == []
    assert unmatched_tracks == [0, 1]
    assert unmatched_detections == [0, 1, 2]

def test_assignment_more_tracks_than_detections():
    cost_matrix = np.array([
        [0.1],
        [0.5],
        [1.0],
    ])

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == [(0, 0)]
    assert unmatched_tracks == [1, 2]
    assert unmatched_detections == []

@pytest.mark.parametrize(
    "num_tracks, num_detections",
    [(0, 0), (0, 3), (3, 0)],
)
def test_assignment_empty_inputs(
    num_tracks,
    num_detections,
):
    cost_matrix = np.zeros(
        (num_tracks, num_detections)
    )

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix)
    )

    assert matches == []
    assert unmatched_tracks == list(range(num_tracks))
    assert unmatched_detections == list(
        range(num_detections)
    )

def test_assignment_threshold_boundary():
    cost_matrix = np.array([[0.7]])

    matches, unmatched_tracks, unmatched_detections = (
        assign_detections(cost_matrix, min_iou=0.3)
    )

    assert matches == [(0, 0)]
    assert unmatched_tracks == []
    assert unmatched_detections == []

def test_assignment_does_not_modify_input():
    cost_matrix = np.array([
        [0.1, 0.6],
        [0.6, 0.8],
    ])

    original = cost_matrix.copy()

    assign_detections(cost_matrix)

    np.testing.assert_array_equal(
        cost_matrix,
        original,
    )

@pytest.mark.parametrize(
    "min_iou", [-0.1, 1.1, float("nan")]
)
def test_assignment_invalid_threshold(min_iou):
    cost_matrix = np.array([[0.5]])

    with pytest.raises(ValueError):
        assign_detections(
            cost_matrix,
            min_iou=min_iou,
        )


