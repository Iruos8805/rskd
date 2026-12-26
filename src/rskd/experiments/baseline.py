from pathlib import Path

from rskd.datasets.metadata import load_sequence_info
from rskd.detection.mot import load_detections
from rskd.tracking.exporter import export_mot_results
from rskd.tracking.runner import SequenceResult, run_sequence


def run_baseline_experiment(
    labels_dir: Path,
    sequence_name: str,
    output_dir: Path,
    min_iou: float = 0.3,
    min_hits: int = 3,
    max_age: int = 30,
    max_prediction_gap: int = 0,
    recovery_max_gap: int = 0,
    recovery_min_iou: float = 0.3,
) -> SequenceResult:

    sequence_dir = labels_dir / sequence_name

    metadata = load_sequence_info(
        sequence_dir / "seqinfo.ini"
    )

    detections = load_detections(
        sequence_dir / "det" / "det.txt"
    )

    result = run_sequence(
        detections=detections,
        num_frames=metadata.num_frames,
        min_iou=min_iou,
        min_hits=min_hits,
        max_age=max_age,
        max_prediction_gap=max_prediction_gap,
        recovery_max_gap=recovery_max_gap,
        recovery_min_iou=recovery_min_iou,
    )

    output_path = output_dir / f"{sequence_name}.txt"

    export_mot_results(
        results=result.results,
        output_path=output_path,
    )

    return result