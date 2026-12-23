import csv
from pathlib import Path

from rskd.tracking.result import TrackingResult


def export_mot_results(
    results: tuple[TrackingResult, ...],
    output_path: Path,
) -> None:

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.writer(file)

        for result in results:
            bbox = result.bbox

            writer.writerow([
                result.frame_id,
                result.track_id,
                f"{bbox.x:.6f}",
                f"{bbox.y:.6f}",
                f"{bbox.w:.6f}",
                f"{bbox.h:.6f}",
                1.0,
                -1,
                -1,
                -1,
            ])


