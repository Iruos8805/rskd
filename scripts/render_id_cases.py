import csv
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np

from rskd.video.reader import read_frames

SEQUENCE = "MOT17-10-FRCNN"

VIDEO = Path(
    f"data/videos/{SEQUENCE}-raw.webm"
)

OUTPUT = Path("outputs/diagnostics/cases")

CASES = [
    ("case_a", 44, [214, 215, 216]),
    ("case_b", 57, [338, 350, 366]),
    ("case_c", 66, [583, 588, 596]),
]

SCALE = 0.5
PANEL_WIDTH = 360
PANEL_HEIGHT = 320


def load_boxes(path):
    boxes = {}

    with path.open() as file:
        for row in csv.reader(file):
            frame_id = int(float(row[0]))
            object_id = int(float(row[1]))

            boxes[(frame_id, object_id)] = tuple(
                float(value) * SCALE
                for value in row[2:6]
            )

    return boxes


def load_associations():
    associations = defaultdict(dict)

    path = Path(
        "outputs/diagnostics/associations.csv"
    )

    with path.open() as file:
        for row in csv.DictReader(file):
            if row["sequence"] != SEQUENCE:
                continue

            key = (
                int(row["frame"]),
                int(row["gt_id"]),
            )

            associations[row["tracker"]][key] = int(
                row["track_id"]
            )

    return associations


def draw_box(image, box, color, label):
    x, y, w, h = map(round, box)

    cv2.rectangle(
        image,
        (x, y),
        (x + w, y + h),
        color,
        2,
    )

    cv2.putText(
        image,
        label,
        (x, max(15, y - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        color,
        2,
        cv2.LINE_AA,
    )


def make_panel(
    frame,
    frame_id,
    gt_id,
    tracker,
    gt_boxes,
    predictions,
    associations,
    fallback_box,
):
    image = frame.copy()

    gt_box = gt_boxes.get((frame_id, gt_id))

    track_id = associations[tracker].get(
        (frame_id, gt_id)
    )

    pred_box = predictions[tracker].get(
        (frame_id, track_id)
    )

    if gt_box is not None:
        draw_box(
            image,
            gt_box,
            (0, 255, 255),
            f"GT {gt_id}",
        )

    if pred_box is not None:
        draw_box(
            image,
            pred_box,
            (0, 255, 0),
            f"ID {track_id}",
        )

    # Crop around the target pedestrian.
    box = gt_box or pred_box or fallback_box
    x, y, w, h = box

    cx = x + w / 2
    cy = y + h / 2

    half_w = max(100, w * 1.2)
    half_h = max(100, h * 0.9)

    left = max(0, int(cx - half_w))
    right = min(image.shape[1], int(cx + half_w))
    top = max(0, int(cy - half_h))
    bottom = min(image.shape[0], int(cy + half_h))

    crop = image[top:bottom, left:right]

    canvas = np.full(
        (PANEL_HEIGHT, PANEL_WIDTH, 3),
        24,
        dtype=np.uint8,
    )

    available_height = PANEL_HEIGHT - 65

    ratio = min(
        PANEL_WIDTH / crop.shape[1],
        available_height / crop.shape[0],
    )

    resized = cv2.resize(
        crop,
        (
            max(1, int(crop.shape[1] * ratio)),
            max(1, int(crop.shape[0] * ratio)),
        ),
    )

    offset_x = (
        PANEL_WIDTH - resized.shape[1]
    ) // 2

    canvas[
        40:40 + resized.shape[0],
        offset_x:offset_x + resized.shape[1],
    ] = resized

    cv2.putText(
        canvas,
        f"{tracker.upper()} | Frame {frame_id}",
        (10, 25),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        1,
        cv2.LINE_AA,
    )

    label = (
        f"Matched ID: {track_id}"
        if track_id is not None
        else "No evaluation match"
    )

    cv2.putText(
        canvas,
        label,
        (10, PANEL_HEIGHT - 10),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (220, 220, 220),
        1,
        cv2.LINE_AA,
    )

    return canvas


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    gt_boxes = load_boxes(
        Path(f"data/train/{SEQUENCE}/gt/gt.txt")
    )

    predictions = {
        tracker: load_boxes(
            Path(
                f"outputs/predictions/testing/"
                f"{tracker}/{SEQUENCE}.txt"
            )
        )
        for tracker in ["baseline", "improved"]
    }

    associations = load_associations()

    required = {
        frame_id
        for _, _, frame_ids in CASES
        for frame_id in frame_ids
    }

    frames = {
        frame_id: frame
        for frame_id, frame in read_frames(VIDEO)
        if frame_id in required
    }

    assert required == set(frames), (
        "Missing required video frames"
    )

    for name, gt_id, frame_ids in CASES:
        fallback_box = gt_boxes[
            (frame_ids[0], gt_id)
        ]

        rows = []

        for tracker in ["baseline", "improved"]:
            panels = []

            for frame_id in frame_ids:
                panels.append(
                    make_panel(
                        frames[frame_id],
                        frame_id,
                        gt_id,
                        tracker,
                        gt_boxes,
                        predictions,
                        associations,
                        fallback_box,
                    )
                )

            rows.append(np.hstack(panels))

        comparison = np.vstack(rows)

        destination = OUTPUT / f"{name}.png"

        if not cv2.imwrite(
            str(destination), comparison
        ):
            raise RuntimeError(
                f"Unable to save {destination}"
            )

        print("Saved:", destination)


if __name__ == "__main__":
    main()
