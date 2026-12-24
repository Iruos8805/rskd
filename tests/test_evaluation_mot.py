from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("trackeval")

from rskd.evaluation.mot import evaluate_mot


def test_perfect_tracking_evaluation(
    tmp_path: Path,
) -> None:

    sequence_name = "synthetic"
    tracker_name = "baseline"

    gt_folder = tmp_path / "gt"
    trackers_folder = tmp_path / "trackers"
    output_folder = tmp_path / "evaluation"

    gt_dir = gt_folder / sequence_name / "gt"
    gt_dir.mkdir(parents=True)

    tracker_dir = trackers_folder / tracker_name
    tracker_dir.mkdir(parents=True)

    ground_truth = "\n".join(
        f"{frame},1,100,100,50,100,1,1,1"
        for frame in range(1, 6)
    )

    predictions = "\n".join(
        f"{frame},1,100,100,50,100,1,-1,-1,-1"
        for frame in range(1, 6)
    )

    (gt_dir / "gt.txt").write_text(
        ground_truth,
        encoding="utf-8",
    )

    (tracker_dir / f"{sequence_name}.txt").write_text(
        predictions,
        encoding="utf-8",
    )

    results, messages = evaluate_mot(
        gt_folder=gt_folder,
        trackers_folder=trackers_folder,
        tracker_names=[tracker_name],
        sequence_info={sequence_name: 5},
        output_folder=output_folder,
    )

    assert (
        messages["MotChallenge2DBox"][tracker_name]
        == "Success"
    )

    metrics = results["MotChallenge2DBox"][
        tracker_name
    ][sequence_name]["pedestrian"]

    assert np.mean(
        metrics["HOTA"]["HOTA"]
    ) == pytest.approx(1.0)

    assert metrics["CLEAR"]["MOTA"] == pytest.approx(1.0)

    assert metrics["Identity"]["IDF1"] == pytest.approx(1.0)

    assert metrics["CLEAR"]["IDSW"] == 0

    assert (
        output_folder
        / tracker_name
        / "pedestrian_summary.txt"
    ).is_file()

    assert (
        output_folder
        / tracker_name
        / "pedestrian_detailed.csv"
    ).is_file()