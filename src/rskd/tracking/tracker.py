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
        max_prediction_gap: int = 0,
        recovery_max_gap: int = 0,
        recovery_min_iou: float = 0.3,
    ) -> None:
        if not 0.0 <= min_iou <= 1.0:
            raise ValueError("min_iou must be between 0 and 1")

        if min_hits < 1:
            raise ValueError("min_hits must be at least 1")

        if max_age < 0:
            raise ValueError("max_age must be non-negative")

        if not 0 <= max_prediction_gap <= max_age:
            raise ValueError(
                "max_prediction_gap must be between 0 and max_age"
            )

        if not 0 <= recovery_max_gap <= max_age:
            raise ValueError(
                "recovery_max_gap must be between 0 and max_age"
            )

        if not 0.0 < recovery_min_iou <= 1.0:
            raise ValueError(
                "recovery_min_iou must be in (0, 1]"
            )

        self.recovery_max_gap = recovery_max_gap
        self.recovery_min_iou = recovery_min_iou
        self.max_prediction_gap = max_prediction_gap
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

    def _recover_matches(
        self,
        detections: list[Detection],
        unmatched_tracks: list[int],
        unmatched_detections: list[int],
    ) -> tuple[list[tuple[int, int]], list[int]]:
        if self.recovery_max_gap == 0:
            return [], unmatched_detections

        eligible_tracks = [
            idx
            for idx in unmatched_tracks
            if self.tracks[idx].is_confirmed(self.min_hits)
            and 1 <= self.tracks[idx].time_since_update - 1
            <= self.recovery_max_gap
        ]

        if not eligible_tracks or not unmatched_detections:
            return [], unmatched_detections

        observed_boxes = [
            self.tracks[idx].last_observed_bbox
            for idx in eligible_tracks
        ]

        remaining_detections = [
            detections[idx]
            for idx in unmatched_detections
        ]

        cost_matrix = build_cost_matrix(
            observed_boxes,
            remaining_detections,
        )

        matches, _, remaining = assign_detections(
            cost_matrix,
            min_iou=self.recovery_min_iou,
        )

        recovered_matches = [
            (
                eligible_tracks[track_idx],
                unmatched_detections[detection_idx],
            )
            for track_idx, detection_idx in matches
        ]

        remaining_indices = [
            unmatched_detections[idx]
            for idx in remaining
        ]

        return recovered_matches, remaining_indices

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
        matches, unmatched_tracks, unmatched_detections = (
            assign_detections(
                cost_matrix,
                min_iou=self.min_iou,
            )
        )

        # Recover unmatched tracks using actual observations.
        recovery_matches, unmatched_detections = (
            self._recover_matches(
                detections,
                unmatched_tracks,
                unmatched_detections,
            )
        )

        matches.extend(recovery_matches)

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
            if track.should_output(
                self.min_hits,
                self.max_prediction_gap,
            )
        ]