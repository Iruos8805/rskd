import pytest

from rskd.datasets.metadata import load_sequence_info


def test_load_sequence_info(tmp_path):  
    path = tmp_path / "seqinfo.ini"

    path.write_text(
        """[Sequence]
name=sample
imDir=img1
frameRate=30
seqLength=600
imWidth=1920
imHeight=1080
imExt=.jpg
"""
    )

    info = load_sequence_info(path)

    assert info.name == "sample"
    assert info.fps == 30
    assert info.num_frames == 600
    assert info.width == 1920
    assert info.height == 1080
    assert info.duration == 20.0


def test_missing_metadata(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_sequence_info(tmp_path / "missing.ini")