from pathlib import Path

from rskd.app.execution import ProgressCallback
from rskd.video.encoding import encode_for_browser


def process_video(
    input_path: Path,
    report_progress: ProgressCallback,
) -> str:
    report_progress(10.0)

    output_path = input_path.parent / "result.mp4"

    encode_for_browser(input_path, output_path)

    report_progress(90.0)

    return f"/results/{input_path.parent.name}"
