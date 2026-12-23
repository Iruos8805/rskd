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

def test_iou_identical_boxes():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(0, 0, 100, 100)

    assert a.iou(b) == 1.0


def test_iou_non_overlapping_boxes():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(200, 200, 100, 100)

    assert a.iou(b) == 0.0


def test_iou_partial_overlap():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(50, 50, 100, 100)

    assert a.iou(b) == pytest.approx(1 / 7)


def test_iou_contained_box():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(25, 25, 50, 50)

    assert a.iou(b) == 0.25


def test_iou_touching_edges():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(100, 0, 100, 100)

    assert a.iou(b) == 0.0


def test_iou_symmetry():
    a = BoundingBox(0, 0, 100, 100)
    b = BoundingBox(50, 50, 100, 100)

    assert a.iou(b) == pytest.approx(b.iou(a))