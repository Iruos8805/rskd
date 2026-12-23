import numpy as np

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