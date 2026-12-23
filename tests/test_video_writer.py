import numpy as np
import pytest

from rskd.video.writer import open_video_writer
from rskd.video.metadata import load_video_info


def test_write_video(tmp_path):
    path = tmp_path / "output.mp4"

    with open_video_writer(path, 10, 64, 48) as writer:
        for _ in range(10):
            frame = np.zeros(
                (48, 64, 3),
                dtype=np.uint8
            )
            writer.write(frame)

    assert path.is_file()

    info = load_video_info(path)

    assert info.num_frames == 10
    assert info.width == 64
    assert info.height == 48
    assert info.fps == pytest.approx(10)
    assert info.duration == pytest.approx(1)


@pytest.mark.parametrize(
    "fps,width,height",
    [
        (0, 64, 48),
        (10, 0, 48),
        (10, 64, 0)
    ]
)
def test_invalid_parameters(tmp_path, fps, width, height):
    with pytest.raises(ValueError):
        with open_video_writer(
            tmp_path / "output.mp4",
            fps,
            width,
            height
        ):
            pass