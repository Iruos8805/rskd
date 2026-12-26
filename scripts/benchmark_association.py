import csv
import statistics
import time
from pathlib import Path

import numpy as np

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.association import (
    assign_detections,
    build_cost_matrix,
)

TARGET_COUNTS = (20, 50, 100, 200, 500)
REPEATS = 10
OUTPUT = Path("outputs/benchmark/association.csv")


def generate_scene(count):
    rng = np.random.default_rng(42)

    boxes = []
    detections = []

    for _ in range(count):
        x = float(rng.uniform(0, 1860))
        y = float(rng.uniform(0, 960))

        w = float(rng.uniform(20, 60))
        h = float(rng.uniform(60, 120))

        boxes.append(
            BoundingBox(x=x, y=y, w=w, h=h)
        )

        detections.append(
            Detection(
                frame_id=1,
                bbox=BoundingBox(
                    x=x + float(rng.normal(0, 5)),
                    y=y + float(rng.normal(0, 5)),
                    w=w,
                    h=h,
                ),
                confidence=0.9,
            )
        )

    rng.shuffle(detections)

    return boxes, detections


def benchmark(count):
    boxes, detections = generate_scene(count)

    # Warm up both operations.
    matrix = build_cost_matrix(boxes, detections)
    assign_detections(matrix, min_iou=0.3)

    matrix_times = []
    assignment_times = []
    total_times = []

    for _ in range(REPEATS):
        start = time.perf_counter()

        matrix = build_cost_matrix(
            boxes, detections
        )

        middle = time.perf_counter()

        matches, _, _ = assign_detections(
            matrix, min_iou=0.3
        )

        end = time.perf_counter()

        matrix_times.append(
            (middle - start) * 1000
        )

        assignment_times.append(
            (end - middle) * 1000
        )

        total_times.append(
            (end - start) * 1000
        )

    return {
        "targets": count,
        "pairwise_comparisons": count ** 2,
        "matrix_ms": round(
            statistics.median(matrix_times), 4
        ),
        "assignment_ms": round(
            statistics.median(assignment_times), 4
        ),
        "total_ms": round(
            statistics.median(total_times), 4
        ),
        "matrix_bytes": matrix.nbytes,
        "valid_pairs": int(
            np.count_nonzero(matrix <= 0.7)
        ),
        "matches": len(matches),
    }


def main():
    results = []

    for count in TARGET_COUNTS:
        result = benchmark(count)
        results.append(result)

        print(
            f"Targets: {count:>3} | "
            f"IoU matrix: {result['matrix_ms']:>9.4f} ms | "
            f"Assignment: {result['assignment_ms']:>9.4f} ms | "
            f"Total: {result['total_ms']:>9.4f} ms"
        )

    OUTPUT.parent.mkdir(
        parents=True, exist_ok=True
    )

    with OUTPUT.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(results[0]),
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nResults saved to {OUTPUT}")


if __name__ == "__main__":
    main()
