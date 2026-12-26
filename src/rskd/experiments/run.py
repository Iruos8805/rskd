from pathlib import Path

import hydra
from omegaconf import DictConfig

from rskd.evaluation.mot import evaluate_mot
from rskd.experiments.baseline import run_baseline_experiment


@hydra.main(
    version_base=None,
    config_path="../../../configs",
    config_name="config",
)
def main(cfg: DictConfig) -> None:

    split = cfg.experiment.split

    if split != "tuning":
        raise ValueError(
            "Only tuning sequences are enabled at this stage"
        )

    labels_dir = Path(cfg.dataset.labels_dir)
    predictions_dir = Path(cfg.experiment.predictions_dir)
    evaluation_dir = Path(cfg.experiment.evaluation_dir)

    sequences = cfg.dataset.splits[split]

    sequence_info: dict[str, int] = {}

    for camera_type, sequence_name in sequences.items():

        print(f"\nSequence: {sequence_name}")
        print(f"Camera type: {camera_type}")

        result = run_baseline_experiment(
            labels_dir=labels_dir,
            sequence_name=sequence_name,
            output_dir=predictions_dir,
            min_iou=cfg.tracker.min_iou,
            min_hits=cfg.tracker.min_hits,
            max_age=cfg.tracker.max_age,
            max_prediction_gap=cfg.tracker.max_prediction_gap,
            recovery_max_gap=cfg.tracker.recovery_max_gap,
            recovery_min_iou=cfg.tracker.recovery_min_iou,
        )

        sequence_info[sequence_name] = result.num_frames

        print("Frames:", result.num_frames)
        print("Detections:", result.num_detections)
        print("IDs created:", result.num_track_ids)
        print("Output records:", len(result.results))
        print(f"Tracking time: {result.elapsed_seconds:.3f}s")
        print(f"Tracking FPS: {result.fps:.2f}")

    _, messages = evaluate_mot(
        gt_folder=labels_dir,
        trackers_folder=predictions_dir.parent,
        tracker_names=[predictions_dir.name],
        sequence_info=sequence_info,
        output_folder=evaluation_dir,
    )

    print("\nEvaluation status:")
    print(messages)


if __name__ == "__main__":
    main()