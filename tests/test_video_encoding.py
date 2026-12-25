from pathlib import Path
from unittest.mock import patch

import pytest

from rskd.video.encoding import encode_for_browser


def test_missing_input(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        encode_for_browser(
            tmp_path / "missing.mp4",
            tmp_path / "output.mp4",
        )


def test_same_input_and_output(tmp_path: Path):
    source = tmp_path / "input.mp4"
    source.touch()

    with pytest.raises(ValueError):
        encode_for_browser(source, source)


def test_encoding_command(tmp_path: Path):
    source = tmp_path / "input.mp4"
    source.touch()

    destination = tmp_path / "results" / "output.mp4"

    with patch(
        "rskd.video.encoding.subprocess.run"
    ) as mock_run:
        encode_for_browser(source, destination)

    mock_run.assert_called_once()

    command = mock_run.call_args.args[0]
    options = mock_run.call_args.kwargs

    assert command[0] == "ffmpeg"
    assert "libx264" in command
    assert "yuv420p" in command
    assert "+faststart" in command
    assert str(source) in command
    assert command[-1] == str(destination)
    assert options["check"] is True
    assert destination.parent.is_dir()