import numpy as np
from scipy.optimize import linear_sum_assignment

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox


def build_cost_matrix(
    predicted_boxes: list[BoundingBox],
    detections: list[Detection],
) -> np.ndarray:

    num_tracks = len(predicted_boxes)
    num_detections = len(detections)

    cost_matrix = np.zeros(
        (num_tracks, num_detections),
        dtype=float,
    )

    for i, predicted_box in enumerate(predicted_boxes):
        for j, detection in enumerate(detections):
            cost_matrix[i, j] = (
                1.0 - predicted_box.iou(detection.bbox)
            )

    return cost_matrix

def assign_detections(
    cost_matrix: np.ndarray,
    min_iou: float = 0.3,
) -> tuple[
    list[tuple[int, int]],
    list[int],
    list[int],
]:
    if not 0.0 <= min_iou <= 1.0:
        raise ValueError("min_iou must be between 0 and 1")

    num_tracks, num_detections = cost_matrix.shape

    unmatched_tracks = set(range(num_tracks))
    unmatched_detections = set(range(num_detections))

    matches = []

    if num_tracks == 0 or num_detections == 0:
        return (
            matches,
            sorted(unmatched_tracks),
            sorted(unmatched_detections),
        )

    max_cost = 1.0 - min_iou

    valid_mask = cost_matrix <= max_cost

    gated_costs = cost_matrix.copy()

    penalty = min(num_tracks, num_detections) + 1.0

    gated_costs[~valid_mask] = penalty

    rows, cols = linear_sum_assignment(gated_costs)

    for row, col in zip(rows, cols):
        if not valid_mask[row, col]:
            continue

        track_idx = int(row)
        detection_idx = int(col)

        matches.append((track_idx, detection_idx))

        unmatched_tracks.remove(track_idx)
        unmatched_detections.remove(detection_idx)

    return (
        matches,
        sorted(unmatched_tracks),
        sorted(unmatched_detections),
    )   