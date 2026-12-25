import subprocess
from pathlib import Path


def encode_for_browser(
    input_path: Path,
    output_path: Path,
) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(input_path)

    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output must differ")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-i", str(input_path),
        "-an",
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_path),
    ]

    subprocess.run(
        command,
        check=True,
        capture_output=True,
    )