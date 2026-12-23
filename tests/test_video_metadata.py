import cv2
import numpy as np
import pytest

from rskd.video.metadata import load_video_info


def test_valid_video(tmp_path):
    path = tmp_path / "sample.avi"

    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"MJPG"),
        10.0,
        (64, 48)
    )

    assert writer.isOpened()

    try:
        for _ in range(20):
            frame = np.zeros(
                (48, 64, 3),
                dtype=np.uint8
            )
            writer.write(frame)
    finally:
        writer.release()

    info = load_video_info(path)

    assert info.width == 64
    assert info.height == 48
    assert info.num_frames == 20
    assert info.fps == pytest.approx(10.0)
    assert info.duration == pytest.approx(2.0)


def test_missing_video(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_video_info(tmp_path / "missing.avi")


def test_invalid_video(tmp_path):
    path = tmp_path / "invalid.avi"
    path.write_text("Not a video")

    with pytest.raises(ValueError):
        load_video_info(path)