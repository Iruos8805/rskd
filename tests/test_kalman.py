import numpy as np
import pytest

from rskd.geometry.bbox import BoundingBox
from rskd.tracking.kalman import KalmanFilter


def test_initialization():
    bbox = BoundingBox(100, 200, 40, 80)

    kf = KalmanFilter()
    kf.initialize(bbox)

    np.testing.assert_allclose(
        kf.x,
        [120, 240, 40, 80, 0, 0, 0, 0],
    )

    assert kf.to_bbox() == bbox


def test_prediction_with_zero_velocity():
    bbox = BoundingBox(100, 200, 40, 80)

    kf = KalmanFilter()
    kf.initialize(bbox)

    predicted = kf.predict()

    assert predicted == bbox


def test_prediction_with_known_velocity():
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 40, 80))

    kf.x[4:] = [5, -3, 2, 4]

    predicted = kf.predict()

    assert predicted == BoundingBox(104, 195, 42, 84)


def test_prediction_increases_uncertainty():
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 40, 80))

    initial_variance = kf.P.diagonal().copy()

    kf.predict()

    assert np.all(kf.P.diagonal() > initial_variance)


def test_update_learns_velocity():
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 40, 80))

    kf.predict()
    corrected = kf.update(
        BoundingBox(110, 200, 40, 80)
    )

    assert corrected.x == pytest.approx(109.65217391)
    assert kf.x[4] == pytest.approx(8.69565217)

    predicted = kf.predict()

    assert predicted.x == pytest.approx(118.34782609)


def test_update_reduces_uncertainty():
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 40, 80))

    kf.predict()

    predicted_variance = kf.P.diagonal().copy()

    kf.update(BoundingBox(110, 200, 40, 80))

    assert np.all(kf.P.diagonal() < predicted_variance)


def test_invalid_dimensions_are_corrected():
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 10, 20))

    kf.x[6:] = [-15, -25]

    predicted = kf.predict()

    assert predicted.w == 1.0
    assert predicted.h == 1.0
    assert kf.x[6] == 0.0
    assert kf.x[7] == 0.0


@pytest.mark.parametrize(
    "dt", [0, -1, float("nan"), float("inf")]
)
def test_invalid_dt(dt):
    kf = KalmanFilter()
    kf.initialize(BoundingBox(100, 200, 40, 80))

    with pytest.raises(ValueError):
        kf.predict(dt=dt)