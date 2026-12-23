from rskd.detection.types import Detection
from rskd.tracking.association import (
    assign_detections,
    build_cost_matrix,
)
from rskd.tracking.track import Track


class Tracker:
    def __init__(
        self,
        min_iou: float = 0.3,
        min_hits: int = 3,
        max_age: int = 30,
    ) -> None:
        if not 0.0 <= min_iou <= 1.0:
            raise ValueError("min_iou must be between 0 and 1")

        if min_hits < 1:
            raise ValueError("min_hits must be at least 1")

        if max_age < 0:
            raise ValueError("max_age must be non-negative")

        self.min_iou = min_iou
        self.min_hits = min_hits
        self.max_age = max_age

        self.tracks: list[Track] = []
        self.next_track_id = 1

    def _create_track(self, detection: Detection) -> None:
        track = Track.from_detection(
            self.next_track_id,
            detection,
        )

        self.tracks.append(track)
        self.next_track_id += 1

    def update(
        self,
        detections: list[Detection],
    ) -> list[Track]:

        # 1. Predict existing tracks
        for track in self.tracks:
            track.advance()

        # 2. Collect predicted bounding boxes
        predicted_boxes = [
            track.bbox for track in self.tracks
        ]

        # 3. Calculate association costs
        cost_matrix = build_cost_matrix(
            predicted_boxes,
            detections,
        )

        # 4. Associate tracks and detections
        matches, _, unmatched_detections = (
            assign_detections(
                cost_matrix,
                min_iou=self.min_iou,
            )
        )

        # 5. Correct matched tracks
        for track_idx, detection_idx in matches:
            self.tracks[track_idx].update(
                detections[detection_idx]
            )

        # 6. Create tracks for unmatched detections
        for detection_idx in unmatched_detections:
            self._create_track(
                detections[detection_idx]
            )

        # 7. Remove expired tracks
        self.tracks = [
            track
            for track in self.tracks
            if not track.is_expired(
                self.max_age,
                self.min_hits,
            )
        ]

        # 8. Return eligible tracks
        return [
            track
            for track in self.tracks
            if track.should_output(self.min_hits)
        ]