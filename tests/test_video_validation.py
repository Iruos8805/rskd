import pytest

from rskd.app.validation import validate_video
from rskd.video.metadata import VideoInfo


def test_missing_video(tmp_path):
    path = tmp_path / "missing.mp4"

    with pytest.raises(ValueError, match="does not exist"):
        validate_video(path)


def test_empty_video(tmp_path):
    path = tmp_path / "empty.mp4"
    path.touch()

    with pytest.raises(ValueError, match="empty"):
        validate_video(path)


def test_corrupted_video(tmp_path):
    path = tmp_path / "invalid.mp4"
    path.write_bytes(b"This is not a video")

    with pytest.raises(ValueError, match="Unable to read"):
        validate_video(path)


@pytest.mark.parametrize("num_frames", [100, 200])
def test_valid_duration(tmp_path, monkeypatch, num_frames):
    path = tmp_path / "valid.mp4"
    path.write_bytes(b"placeholder")

    info = VideoInfo(
        fps=10.0,
        num_frames=num_frames,
        width=640,
        height=480,
    )

    monkeypatch.setattr(
        "rskd.app.validation.load_video_info",
        lambda path: info,
    )

    assert validate_video(path) == info


def test_excessive_duration(tmp_path, monkeypatch):
    path = tmp_path / "long.mp4"
    path.write_bytes(b"placeholder")

    info = VideoInfo(
        fps=10.0,
        num_frames=201,
        width=640,
        height=480,
    )

    monkeypatch.setattr(
        "rskd.app.validation.load_video_info",
        lambda path: info,
    )

    with pytest.raises(ValueError, match="exceeds 20 seconds"):
        validate_video(path)
