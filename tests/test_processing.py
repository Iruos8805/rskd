import numpy as np

from rskd.app.processing import process_video
from rskd.detection.types import Detection
from rskd.geometry.bbox import BoundingBox
from rskd.video.metadata import load_video_info
from rskd.video.writer import open_video_writer


class FakeDetector:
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


def test_process_video(tmp_path):
    input_path = tmp_path / "input.mp4"

    with open_video_writer(
        path=input_path,
        fps=10.0,
        width=100,
        height=80,
    ) as writer:
        for _ in range(10):
            writer.write(
                np.zeros(
                    (80, 100, 3),
                    dtype=np.uint8,
                )
            )

    progress = []

    result = process_video(
        input_path=input_path,
        report_progress=progress.append,
        detector=FakeDetector(),
    )

    assert result.result_url == f"/results/{tmp_path.name}"
    assert len(result.tracks) == 1
    assert result.tracks[0].track_id == 1
    assert result.tracks[0].first_seen == 0.0
    assert result.tracks[0].last_seen == 0.9

    output_path = tmp_path / "result.mp4"

    assert output_path.is_file()
    assert not (tmp_path / "annotated.mp4").exists()
    assert load_video_info(output_path).num_frames == 10

    assert progress[0] == 5.0
    assert progress[-1] == 99.0
    assert progress == sorted(progress)


def test_process_video_uses_improved_tracker(
    tmp_path,
    monkeypatch,
):
    from rskd.app import processing
    from rskd.video.pipeline import VideoTrackingResult

    captured = {}

    def fake_track_video(**kwargs):
        captured.update(kwargs)

        return VideoTrackingResult(
            frames_processed=10,
            tracks=(),
        )

    monkeypatch.setattr(
        processing,
        "track_video",
        fake_track_video,
    )

    monkeypatch.setattr(
        processing,
        "encode_for_browser",
        lambda *_: None,
    )

    process_video(
        input_path=tmp_path / "input.mp4",
        report_progress=lambda _: None,
        detector=FakeDetector(),
    )

    assert captured["min_iou"] == 0.3
    assert captured["min_hits"] == 3
    assert captured["max_age"] == 30
    assert captured["max_prediction_gap"] == 1
    assert captured["recovery_max_gap"] == 10
    assert captured["recovery_min_iou"] == 0.5
