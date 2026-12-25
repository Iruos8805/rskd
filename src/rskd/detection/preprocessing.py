import cv2
import numpy as np


def prepare_image(frame: np.ndarray) -> np.ndarray:
    if frame.ndim != 3 or frame.shape[2] != 3:
        raise ValueError("Expected a three-channel BGR image")

    if frame.size == 0:
        raise ValueError("Image must not be empty")

    if frame.dtype != np.uint8:
        raise ValueError("Expected a uint8 image")

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    return np.expand_dims(rgb, axis=0)
