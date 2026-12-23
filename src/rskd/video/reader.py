from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np


def read_frames(
    path: Path
) -> Iterator[tuple[int, np.ndarray]]:

    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    cap = cv2.VideoCapture(str(path))

    try:
        if not cap.isOpened():
            raise ValueError("Unable to open video")

        frame_number = 1

        while True:
            success, frame = cap.read()

            if not success:
                break

            yield frame_number, frame

            frame_number += 1

    finally:
        cap.release()