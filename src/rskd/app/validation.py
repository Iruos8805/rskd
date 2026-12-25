from pathlib import Path

from rskd.video.metadata import VideoInfo, load_video_info

MAX_VIDEO_DURATION = 20.0


def validate_video(path: Path) -> VideoInfo:
    if not path.is_file():
        raise ValueError("Video file does not exist")

    if path.stat().st_size == 0:
        raise ValueError("Video file is empty")

    try:
        info = load_video_info(path)
    except (ValueError, OSError) as exc:
        raise ValueError("Unable to read video") from exc

    if info.duration > MAX_VIDEO_DURATION:
        raise ValueError(
            f"Video exceeds {MAX_VIDEO_DURATION:g} seconds"
        )

    return info
