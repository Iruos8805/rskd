import pytest

from rskd.detection.mot import load_detections


def test_load_detections(tmp_path):
    path = tmp_path / "det.txt"

    path.write_text(
        "1,-1,100,50,80,200,0.95\n"
        "1,-1,300,70,60,180,0.87\n"
        "2,-1,105,52,80,200,0.92\n"
    )

    detections = load_detections(path)

    assert len(detections) == 2
    assert len(detections[1]) == 2
    assert len(detections[2]) == 1

    detection = detections[1][0]

    assert detection.frame_id == 1
    assert detection.bbox.x == 100
    assert detection.bbox.y == 50
    assert detection.bbox.w == 80
    assert detection.bbox.h == 200
    assert detection.confidence == pytest.approx(0.95)


def test_empty_file(tmp_path):
    path = tmp_path / "det.txt"
    path.write_text("")

    assert load_detections(path) == {}


def test_missing_file(tmp_path):
    path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        load_detections(path)


def test_invalid_columns(tmp_path):
    path = tmp_path / "det.txt"
    path.write_text("1,-1,100,50\n")

    with pytest.raises(ValueError):
        load_detections(path)


def test_frame_without_detections(tmp_path):
    path = tmp_path / "det.txt"

    path.write_text(
        "1,-1,100,50,80,200,0.95\n"
        "3,-1,105,52,80,200,0.92\n"
    )

    detections = load_detections(path)

    assert detections.get(2, []) == []