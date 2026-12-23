from contextlib import contextmanager
from pathlib import Path

import cv2


@contextmanager
def open_video_writer(
    path: Path,
    fps: float,
    width: int,
    height: int
):
    path = Path(path)

    if fps <= 0 or width <= 0 or height <= 0:
        raise ValueError("Invalid video dimensions or FPS")

    path.parent.mkdir(parents=True, exist_ok=True)

    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    try:
        if not writer.isOpened():
            raise ValueError("Unable to create output video")

        yield writer

    finally:
        writer.release()