from dataclasses import dataclass
from pathlib import Path

import cv2


@dataclass(frozen=True)
class VideoInfo:
    fps: float
    num_frames: int
    width: int
    height: int

    @property
    def duration(self) -> float:
        return self.num_frames / self.fps


def load_video_info(path: Path) -> VideoInfo:
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    cap = cv2.VideoCapture(str(path))

    try:
        if not cap.isOpened():
            raise ValueError("Unable to open video")

        fps = cap.get(cv2.CAP_PROP_FPS)
        num_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        if fps <= 0 or min(num_frames, width, height) <= 0:
            raise ValueError("Invalid video metadata")

        return VideoInfo(
            fps=fps,
            num_frames=num_frames,
            width=width,
            height=height
        )

    finally:
        cap.release()