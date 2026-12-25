import numpy as np
import pytest

from rskd.detection.preprocessing import prepare_image


def test_prepare_image():
    frame = np.zeros((10, 20, 3), dtype=np.uint8)
    frame[0, 0] = [255, 100, 50]

    result = prepare_image(frame)

    assert result.shape == (1, 10, 20, 3)
    assert result.dtype == np.uint8
    assert result[0, 0, 0].tolist() == [50, 100, 255]


@pytest.mark.parametrize(
    "frame",
    [
        np.zeros((10, 20), dtype=np.uint8),
        np.zeros((10, 20, 4), dtype=np.uint8),
        np.zeros((10, 20, 3), dtype=np.float32),
        np.zeros((0, 20, 3), dtype=np.uint8),
    ],
)
def test_prepare_image_rejects_invalid_input(frame):
    with pytest.raises(ValueError):
        prepare_image(frame)
