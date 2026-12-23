import csv

from rskd.geometry.bbox import BoundingBox
from rskd.tracking.exporter import export_mot_results
from rskd.tracking.result import TrackingResult


def make_result(
    frame_id: int = 1,
    track_id: int = 1,
    x: float = 100.0,
) -> TrackingResult:
    return TrackingResult(
        frame_id=frame_id,
        track_id=track_id,
        bbox=BoundingBox(x, 200, 40, 80),
    )


def test_export_mot_format(tmp_path):
    results = (
        make_result(),
    )

    output_path = tmp_path / "results.txt"

    export_mot_results(results, output_path)

    with output_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.reader(file))

    assert len(rows) == 1
    assert len(rows[0]) == 10

    assert rows[0] == [
        "1",
        "1",
        "100.000000",
        "200.000000",
        "40.000000",
        "80.000000",
        "1.0",
        "-1",
        "-1",
        "-1",
    ]

def test_export_multiple_results(tmp_path):
    results = (
        make_result(frame_id=1, track_id=1),
        make_result(frame_id=1, track_id=2),
        make_result(frame_id=2, track_id=1),
    )

    output_path = tmp_path / "results.txt"

    export_mot_results(results, output_path)

    with output_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.reader(file))

    assert len(rows) == 3

    assert [row[:2] for row in rows] == [
        ["1", "1"],
        ["1", "2"],
        ["2", "1"],
    ]


def test_export_creates_directories(tmp_path):
    output_path = (
        tmp_path
        / "baseline"
        / "data"
        / "results.txt"
    )

    export_mot_results(
        (make_result(),),
        output_path,
    )

    assert output_path.exists()
    assert output_path.is_file()


def test_export_coordinate_precision(tmp_path):
    results = (
        make_result(x=100.123456789),
    )

    output_path = tmp_path / "results.txt"

    export_mot_results(results, output_path)

    with output_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.reader(file))

    assert rows[0][2] == "100.123457"


def test_export_empty_results(tmp_path):
    output_path = tmp_path / "results.txt"

    export_mot_results(
        (),
        output_path,
    )

    assert output_path.exists()

    assert output_path.read_text() == ""

def test_export_overwrites_existing_file(tmp_path):
    output_path = tmp_path / "results.txt"

    export_mot_results(
        (
            make_result(frame_id=1),
            make_result(frame_id=2),
        ),
        output_path,
    )

    export_mot_results(
        (
            make_result(frame_id=3),
        ),
        output_path,
    )

    with output_path.open(
        newline="",
        encoding="utf-8",
    ) as file:
        rows = list(csv.reader(file))

    assert len(rows) == 1
    assert rows[0][0] == "3"


