from pathlib import Path

import trackeval


def evaluate_mot(
    gt_folder: Path,
    trackers_folder: Path,
    tracker_names: list[str],
    sequence_info: dict[str, int],
    output_folder: Path,
) -> tuple[dict, dict]:
    """Evaluate pedestrian tracking results using TrackEval."""

    dataset_config = (
        trackeval.datasets.MotChallenge2DBox
        .get_default_dataset_config()
    )

    dataset_config.update({
        "GT_FOLDER": str(gt_folder.resolve()),
        "TRACKERS_FOLDER": str(trackers_folder.resolve()),
        "TRACKERS_TO_EVAL": tracker_names,
        "TRACKER_SUB_FOLDER": "",
        "SKIP_SPLIT_FOL": True,
        "CLASSES_TO_EVAL": ["pedestrian"],
        "DO_PREPROC": True,
        "SEQ_INFO": sequence_info,
        "OUTPUT_FOLDER": str(output_folder.resolve()),
        "PRINT_CONFIG": False,
    })

    eval_config = (
        trackeval.Evaluator.get_default_eval_config()
    )

    eval_config.update({
        "USE_PARALLEL": False,
        "PRINT_CONFIG": False,
        "PRINT_RESULTS": True,
        "OUTPUT_SUMMARY": True,
        "OUTPUT_DETAILED": True,
        "PLOT_CURVES": False,
        "TIME_PROGRESS": False,
        "LOG_ON_ERROR": None,
    })

    dataset = trackeval.datasets.MotChallenge2DBox(
        dataset_config
    )

    evaluator = trackeval.Evaluator(eval_config)

    metrics = [
        trackeval.metrics.HOTA(),
        trackeval.metrics.CLEAR(),
        trackeval.metrics.Identity(),
    ]

    return evaluator.evaluate([dataset], metrics)