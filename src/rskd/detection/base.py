from typing import Protocol

import numpy as np

from rskd.detection.types import Detection


class Detector(Protocol):

    def detect(
        self,
        frame_id: int,
        frame: np.ndarray,
    ) -> list[Detection]:
        ...
