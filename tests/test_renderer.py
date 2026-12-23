import numpy as np
import pytest

from rskd.datasets.metadata import SequenceInfo
from rskd.geometry.bbox import BoundingBox
from rskd.tracking.result import TrackingResult
from rskd.video.metadata import load_video_info
from rskd.video.reader import read_frames
from rskd.video.writer import open_video_writer
from rskd.visualization.renderer import render_tracking_video


@pytest.fixture
def synthetic_video(tmp_path):
    path = tmp_path / "input.mp4"

    with open_video_writer(
        path=path,
        fps=30,
        width=320,
        height=240,
    ) as writer:

        for _ in range(5):
            frame = np.zeros(
                (240, 320, 3),
                dtype=np.uint8,
            )

            writer.write(frame)

    return path


def make_sequence_info(num_frames=5):
    return SequenceInfo(
        name="synthetic",
        image_dir="img1",
        fps=30,
        num_frames=num_frames,
        width=640,
        height=480,
        image_ext=".jpg",
    )


def test_render_tracking_video(
    synthetic_video,
    tmp_path,
):
    output_path = tmp_path / "tracked.mp4"

    results = (
        TrackingResult(
            1,
            1,
            BoundingBox(100, 200, 80, 160),
        ),
    )

    frames_written = render_tracking_video(
        video_path=synthetic_video,
        output_path=output_path,
        sequence_info=make_sequence_info(),
        results=results,
    )

    assert frames_written == 5
    assert output_path.is_file()

    info = load_video_info(output_path)

    assert info.num_frames == 5
    assert info.width == 320
    assert info.height == 240
    assert info.fps == pytest.approx(30.0)

    frames = list(read_frames(output_path))

    assert len(frames) == 5

    first_frame = frames[0][1]

    region = first_frame[95:110, 45:95]

    assert np.count_nonzero(region) > 0


def test_renderer_rejects_frame_mismatch(
    synthetic_video,
    tmp_path,
):
    with pytest.raises(
        ValueError,
        match="frame counts do not match",
    ):
        render_tracking_video(
            video_path=synthetic_video,
            output_path=tmp_path / "tracked.mp4",
            sequence_info=make_sequence_info(
                num_frames=10
            ),
            results=(),
        )

def test_renderer_rejects_same_path(
    synthetic_video,
):
    with pytest.raises(
        ValueError,
        match="Input and output paths",
    ):
        render_tracking_video(
            video_path=synthetic_video,
            output_path=synthetic_video,
            sequence_info=make_sequence_info(),
            results=(),
        )

