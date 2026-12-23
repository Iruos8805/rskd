from collections import defaultdict
from pathlib import Path

from pandas.errors import EmptyDataError

from rskd.datasets.csv_reader import read_csv_file
from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox

MOT_COLUMNS = [
    "frame",
    "id",
    "x",
    "y",
    "width",
    "height",
    "confidence",
]


def load_detections(
    path: Path,
) -> dict[int, list[Detection]]:

    try:
        df = read_csv_file(path, MOT_COLUMNS)
    except EmptyDataError:
        return {}

    detections = defaultdict(list)

    for row in df.itertuples(index=False):

        bbox = BoundingBox(
            float(row.x),
            float(row.y),
            float(row.width),
            float(row.height),
        )

        detection = Detection(
            frame_id=int(row.frame),
            bbox=bbox,
            confidence=float(row.confidence),
        )

        detections[detection.frame_id].append(detection)

    return dict(detections)