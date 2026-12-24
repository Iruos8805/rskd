from pathlib import Path

from rskd.experiments.baseline import run_baseline_experiment


def test_run_baseline_experiment(tmp_path: Path) -> None:

    labels_dir = tmp_path / "labels"
    sequence_name = "synthetic"
    sequence_dir = labels_dir / sequence_name

    det_dir = sequence_dir / "det"
    det_dir.mkdir(parents=True)

    metadata = """[Sequence]
name=synthetic
imDir=img1
frameRate=30
seqLength=5
imWidth=640
imHeight=480
imExt=.jpg
"""

    (sequence_dir / "seqinfo.ini").write_text(
        metadata,
        encoding="utf-8",
    )

    detections = "\n".join(
        f"{frame},-1,100,100,50,100,1"
        for frame in range(1, 6)
    )

    (det_dir / "det.txt").write_text(
        detections,
        encoding="utf-8",
    )

    output_dir = tmp_path / "predictions"

    result = run_baseline_experiment(
        labels_dir=labels_dir,
        sequence_name=sequence_name,
        output_dir=output_dir,
        min_hits=1,
    )

    output_path = output_dir / "synthetic.txt"

    assert result.num_frames == 5
    assert result.num_detections == 5
    assert result.num_track_ids == 1
    assert len(result.results) == 5

    assert output_path.is_file()

    lines = output_path.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 5

    for frame, line in enumerate(lines, start=1):
        columns = line.split(",")

        assert len(columns) == 10
        assert int(columns[0]) == frame
        assert int(columns[1]) == 1