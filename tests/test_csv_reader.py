import pytest

from rskd.datasets.csv_reader import read_csv_file


def test_valid_csv(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("1,10,20\n2,30,40\n")

    df = read_csv_file(path, ["id", "x", "y"])

    assert df.shape == (2, 3)
    assert list(df.columns) == ["id", "x", "y"]
    assert df.iloc[0]["x"] == 10


def test_missing_file(tmp_path):
    path = tmp_path / "missing.csv"

    with pytest.raises(FileNotFoundError):
        read_csv_file(path, ["id", "x", "y"])


def test_invalid_columns(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("1,10\n")

    with pytest.raises(ValueError):
        read_csv_file(path, ["id", "x", "y"])


def test_missing_values(tmp_path):
    path = tmp_path / "sample.csv"
    path.write_text("1,,20\n")

    with pytest.raises(ValueError):
        read_csv_file(path, ["id", "x", "y"])