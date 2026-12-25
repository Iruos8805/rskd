from pathlib import Path

import numpy as np
import onnxruntime as ort

from rskd.detection.preprocessing import prepare_image
from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox


class ONNXPersonDetector:
    PERSON_CLASS_ID = 1

    def __init__(
        self,
        model_path: Path,
        confidence_threshold: float = 0.5,
    ) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(model_path)

        if not 0.0 <= confidence_threshold <= 1.0:
            raise ValueError(
                "Confidence threshold must be between 0 and 1"
            )

        self.confidence_threshold = confidence_threshold

        self.session = ort.InferenceSession(
            str(model_path),
            providers=["CPUExecutionProvider"],
        )

        self.input_name = self.session.get_inputs()[0].name

    def detect(
        self,
        frame_id: int,
        frame: np.ndarray,
    ) -> list[Detection]:
        image = prepare_image(frame)
        height, width = frame.shape[:2]

        boxes, classes, scores, count = self.session.run(
            [
                "detection_boxes:0",
                "detection_classes:0",
                "detection_scores:0",
                "num_detections:0",
            ],
            {self.input_name: image},
        )

        detections: list[Detection] = []

        num_detections = min(
            int(count[0]),
            len(boxes[0]),
            len(classes[0]),
            len(scores[0]),
        )

        for index in range(num_detections):
            class_id = int(classes[0][index])
            confidence = float(scores[0][index])

            if class_id != self.PERSON_CLASS_ID:
                continue

            if confidence < self.confidence_threshold:
                continue

            ymin, xmin, ymax, xmax = np.clip(
                boxes[0][index], 0.0, 1.0
            )

            x1 = float(xmin * width)
            y1 = float(ymin * height)
            x2 = float(xmax * width)
            y2 = float(ymax * height)

            if x2 <= x1 or y2 <= y1:
                continue

            detections.append(
                Detection(
                    frame_id=frame_id,
                    bbox=BoundingBox(
                        x=x1,
                        y=y1,
                        w=x2 - x1,
                        h=y2 - y1,
                    ),
                    confidence=confidence,
                )
            )

        return detections
