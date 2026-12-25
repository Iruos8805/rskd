from pathlib import Path
from shutil import copyfile

from rskd.app.execution import ProgressCallback


def process_video(
    input_path: Path,
    report_progress: ProgressCallback,
) -> str:
    report_progress(10.0)

    output_path = input_path.parent / "result.video"

    copyfile(input_path, output_path)

    report_progress(90.0)

    return f"/results/{input_path.parent.name}"
