import subprocess
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "data/videos/MOT17-05-FRCNN-raw.webm"
)

URL = (
    "https://motchallenge.net/sequenceVideos/"
    "MOT17-05-FRCNN-raw.webm"
)


def main():
    SOURCE.parent.mkdir(parents=True, exist_ok=True)

    if not SOURCE.exists():
        print("Downloading preview video...")
        urlretrieve(URL, SOURCE)

    samples = ROOT / "samples"
    samples.mkdir(exist_ok=True)

    for name, duration in [
        ("valid_05.mp4", 15),
        ("invalid_05.mp4", 25),
    ]:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i", str(SOURCE),
                "-t", str(duration),
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                "-an",
                str(samples / name),
            ],
            check=True,
        )

        print(f"Created {name}")


if __name__ == "__main__":
    main()
