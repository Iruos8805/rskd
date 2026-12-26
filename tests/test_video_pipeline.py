import numpy as np
import pytest

from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.video.metadata import load_video_info
from rskd.video.pipeline import track_video
from rskd.video.writer import open_video_writer


class MovingPersonDetector:
    def detect(self, frame_id, frame):
        return [
            Detection(
                frame_id=frame_id,
                bbox=BoundingBox(
                    x=10 + frame_id,
                    y=10,
                    w=20,
                    h=30,
                ),
                confidence=0.9,
            )
        ]


class EmptyDetector:
    def detect(self, frame_id, frame):
        return []


@pytest.fixture
def sample_video(tmp_path):
    path = tmp_path / "input.mp4"

    with open_video_writer(
        path=path,
        fps=10.0,
        width=100,
        height=80,
    ) as writer:
        for _ in range(10):
            frame = np.zeros(
                (80, 100, 3),
                dtype=np.uint8,
            )
            writer.write(frame)

    return path


def test_track_video(sample_video, tmp_path):
    output = tmp_path / "tracked.mp4"
    progress = []

    result = track_video(
        input_path=sample_video,
        output_path=output,
        detector=MovingPersonDetector(),
        report_progress=progress.append,
    )

    assert result.frames_processed == 10
    assert len(result.tracks) == 1

    track = result.tracks[0]

    assert track.track_id == 1
    assert track.first_seen == pytest.approx(0.0)
    assert track.last_seen == pytest.approx(0.9)

    assert output.is_file()

    info = load_video_info(output)

    assert info.num_frames == 10
    assert info.fps == pytest.approx(10.0)

    assert progress[0] == 0.0
    assert progress[-1] == 100.0
    assert progress == sorted(progress)


def test_track_video_without_detections(
    sample_video,
    tmp_path,
):
    output = tmp_path / "empty.mp4"

    result = track_video(
        input_path=sample_video,
        output_path=output,
        detector=EmptyDetector(),
        report_progress=lambda _: None,
    )

    assert result.frames_processed == 10
    assert result.tracks == ()
    assert output.is_file()


def test_track_video_rejects_same_path(sample_video):
    with pytest.raises(ValueError, match="different"):
        track_video(
            input_path=sample_video,
            output_path=sample_video,
            detector=EmptyDetector(),
            report_progress=lambda _: None,
        )


def test_track_ids_reset_between_videos(
    sample_video,
    tmp_path,
):
    detector = MovingPersonDetector()

    for index in range(2):
        result = track_video(
            input_path=sample_video,
            output_path=tmp_path / f"result_{index}.mp4",
            detector=detector,
            report_progress=lambda _: None,
        )

        assert len(result.tracks) == 1
        assert result.tracks[0].track_id == 1


class MissingFinalFrameDetector(MovingPersonDetector):
    def detect(self, frame_id, frame):
        if frame_id == 10:
            return []

        return super().detect(frame_id, frame)


def test_prediction_output_preserves_observation_timestamp(
    sample_video,
    tmp_path,
    monkeypatch,
):
    from rskd.video import pipeline

    emitted_frames = []

    def capture_annotations(frame, frame_id, results):
        if results:
            emitted_frames.append(frame_id)

    monkeypatch.setattr(
        pipeline,
        "annotate_frame",
        capture_annotations,
    )

    result = track_video(
        input_path=sample_video,
        output_path=tmp_path / "predicted.mp4",
        detector=MissingFinalFrameDetector(),
        report_progress=lambda _: None,
        max_prediction_gap=1,
        recovery_max_gap=10,
        recovery_min_iou=0.5,
    )

    assert emitted_frames == list(range(3, 11))

    assert len(result.tracks) == 1

    track = result.tracks[0]

    assert track.track_id == 1
    assert track.first_seen == pytest.approx(0.0)
    assert track.last_seen == pytest.approx(0.8)
