from contextlib import closing

import cv2
import numpy as np
import pytest

from rskd.video.reader import read_frames


@pytest.fixture
def sample_video(tmp_path):
    path = tmp_path / "sample.avi"

    writer = cv2.VideoWriter(
        str(path),
        cv2.VideoWriter_fourcc(*"MJPG"),
        10.0,
        (64, 48)
    )

    assert writer.isOpened()

    try:
        for _ in range(5):
            frame = np.zeros(
                (48, 64, 3),
                dtype=np.uint8
            )
            writer.write(frame)
    finally:
        writer.release()

    return path


def test_read_frames(sample_video):
    frames = list(read_frames(sample_video))

    assert len(frames) == 5
    assert frames[0][0] == 1
    assert frames[-1][0] == 5
    assert frames[0][1].shape == (48, 64, 3)


def test_missing_video(tmp_path):
    with pytest.raises(FileNotFoundError):
        list(read_frames(tmp_path / "missing.avi"))


def test_partial_read(sample_video):
    with closing(read_frames(sample_video)) as frames:
        number, frame = next(frames)

        assert number == 1
        assert frame.shape == (48, 64, 3)