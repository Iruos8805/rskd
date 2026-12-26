import csv
from pathlib import Path

import numpy as np
import trackeval
from scipy.optimize import linear_sum_assignment

ROOT = Path("outputs/predictions/testing")
OUTPUT = Path("outputs/diagnostics")
SEQUENCES = {
    "MOT17-04-FRCNN": 1050,
    "MOT17-10-FRCNN": 654,
}


def create_dataset():
    config = (
        trackeval.datasets.MotChallenge2DBox
        .get_default_dataset_config()
    )

    config.update({
        "GT_FOLDER": str(Path("data/train").resolve()),
        "TRACKERS_FOLDER": str(ROOT.resolve()),
        "TRACKERS_TO_EVAL": ["baseline", "improved"],
        "TRACKER_SUB_FOLDER": "",
        "SKIP_SPLIT_FOL": True,
        "CLASSES_TO_EVAL": ["pedestrian"],
        "DO_PREPROC": True,
        "SEQ_INFO": SEQUENCES,
        "PRINT_CONFIG": False,
    })

    return trackeval.datasets.MotChallenge2DBox(config)


def extract_matches(dataset, tracker, sequence):
    raw = dataset.get_raw_seq_data(tracker, sequence)

    # Preserve original ground-truth IDs.
    original_gt_ids = []

    for t in range(raw["num_timesteps"]):
        mask = (
            (raw["gt_classes"][t] == 1)
            & (raw["gt_extras"][t]["zero_marked"] != 0)
        )
        original_gt_ids.append(raw["gt_ids"][t][mask])

    # Carry original tracker IDs through preprocessing.
    # CLEAR does not use detection confidence.
    raw["tracker_confidences"] = [
        ids.astype(float)
        for ids in raw["tracker_ids"]
    ]

    data = dataset.get_preprocessed_seq_data(
        raw, "pedestrian"
    )

    metric = trackeval.metrics.CLEAR()
    official = metric.eval_sequence(data)

    previous = np.full(data["num_gt_ids"], np.nan)
    previous_timestep = previous.copy()

    last_matches = {}
    matches = {}
    switches = []

    eps = np.finfo(float).eps

    for t, (gt_ids, tracker_ids) in enumerate(
        zip(data["gt_ids"], data["tracker_ids"])
    ):
        if len(gt_ids) == 0 or len(tracker_ids) == 0:
            continue

        similarity = data["similarity_scores"][t]

        score = (
            tracker_ids[None, :]
            == previous_timestep[gt_ids[:, None]]
        )

        score = 1000 * score + similarity
        score[similarity < metric.threshold - eps] = 0

        rows, cols = linear_sum_assignment(-score)

        valid = score[rows, cols] > eps
        rows, cols = rows[valid], cols[valid]

        matched_gt = gt_ids[rows]
        matched_tracker = tracker_ids[cols]

        for row, col, gt, pred in zip(
            rows, cols, matched_gt, matched_tracker
        ):
            gt_id = int(original_gt_ids[t][row])

            track_id = int(
                data["tracker_confidences"][t][col]
            )

            frame = t + 1

            matches[(gt_id, frame)] = track_id

            if (
                not np.isnan(previous[gt])
                and previous[gt] != pred
            ):
                old_frame, old_id = last_matches[gt_id]

                switches.append({
                    "sequence": sequence,
                    "tracker": tracker,
                    "gt_id": gt_id,
                    "previous_frame": old_frame,
                    "frame": frame,
                    "old_id": old_id,
                    "new_id": track_id,
                    "gap": frame - old_frame - 1,
                    "iou": round(
                        float(similarity[row, col]), 4
                    ),
                })

            last_matches[gt_id] = (frame, track_id)

        previous[matched_gt] = matched_tracker

        previous_timestep[:] = np.nan
        previous_timestep[matched_gt] = matched_tracker

    assert len(switches) == int(official["IDSW"]), (
        f"Switch count mismatch: {tracker} {sequence}"
    )

    print(
        f"{sequence:20} {tracker:10} "
        f"Extracted: {len(switches):4} "
        f"TrackEval: {int(official['IDSW']):4}"
    )

    return matches, switches


def find_preserved_cases(switches, other_matches):
    cases = []

    for event in switches:
        gt_id = event["gt_id"]
        start = event["previous_frame"]
        end = event["frame"]

        first = other_matches.get((gt_id, start))
        last = other_matches.get((gt_id, end))

        if first is None or last is None:
            continue

        if first != last:
            continue

        intermediate = {
            other_matches[(gt_id, frame)]
            for frame in range(start, end + 1)
            if (gt_id, frame) in other_matches
        }

        if intermediate != {first}:
            continue

        cases.append({
            **event,
            "preserved_id": first,
        })

    return cases


def write_csv(path, rows, fields):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    dataset = create_dataset()

    all_switches = []
    corrected = []
    introduced = []
    association_rows = []

    for sequence in SEQUENCES:
        baseline_matches, baseline_switches = (
            extract_matches(dataset, "baseline", sequence)
        )

        improved_matches, improved_switches = (
            extract_matches(dataset, "improved", sequence)
        )

        for tracker, matches in [
            ("baseline", baseline_matches),
            ("improved", improved_matches),
        ]:
            for (gt_id, frame), track_id in matches.items():
                association_rows.append({
                    "sequence": sequence,
                    "tracker": tracker,
                    "gt_id": gt_id,
                    "frame": frame,
                    "track_id": track_id,
                })

        all_switches.extend(baseline_switches)
        all_switches.extend(improved_switches)

        corrected.extend(
            find_preserved_cases(
                baseline_switches, improved_matches
            )
        )

        introduced.extend(
            find_preserved_cases(
                improved_switches, baseline_matches
            )
        )

    fields = [
        "sequence",
        "tracker",
        "gt_id",
        "previous_frame",
        "frame",
        "old_id",
        "new_id",
        "gap",
        "iou",
    ]

    write_csv(
        OUTPUT / "all_switches.csv",
        all_switches,
        fields,
    )

    write_csv(
        OUTPUT / "corrected_candidates.csv",
        corrected,
        fields + ["preserved_id"],
    )

    write_csv(
        OUTPUT / "introduced_candidates.csv",
        introduced,
        fields + ["preserved_id"],
    )

    write_csv(
        OUTPUT / "associations.csv",
        association_rows,
        [
            "sequence",
            "tracker",
            "gt_id",
            "frame",
            "track_id",
        ],
    )

    print("\n=== CORRECTED SWITCH CANDIDATES ===")

    for case in corrected:
        print(case)

    print("\n=== SUMMARY ===")
    print("Total switch events:", len(all_switches))
    print("Corrected candidates:", len(corrected))
    print("Introduced candidates:", len(introduced))
    print("Output directory:", OUTPUT)


if __name__ == "__main__":
    main()
