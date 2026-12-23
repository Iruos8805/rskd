import pytest

from rskd.geometry.bbox import BoundingBox


def test_centroid():
    box = BoundingBox(100, 50, 80, 200)

    assert box.centroid == (140.0, 150.0)


def test_area():
    box = BoundingBox(100, 50, 80, 200)

    assert box.area == 16000


def test_xyxy():
    box = BoundingBox(100, 50, 80, 200)

    assert box.xyxy == (100, 50, 180, 250)


def test_invalid_dimensions():
    with pytest.raises(ValueError):
        BoundingBox(100, 50, -80, 200)