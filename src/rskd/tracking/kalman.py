import numpy as np

from rskd.geometry.bbox import BoundingBox


class KalmanFilter:

    def __init__(self) -> None:
        self.F = np.eye(8)
        self.H = np.eye(4, 8)

        self.P = np.diag([
            10.0, 10.0, 10.0, 10.0,
            100.0, 100.0, 100.0, 100.0,
        ])

        self.Q = np.eye(8)

        self.R = np.diag([
            4.0, 4.0, 9.0, 9.0,
        ])

        self.x = np.zeros(8)

    @staticmethod
    def bbox_to_measurement(
        bbox: BoundingBox,
    ) -> np.ndarray:
        return np.array([
            bbox.x + bbox.w / 2,
            bbox.y + bbox.h / 2,
            bbox.w,
            bbox.h,
        ], dtype=float)

    def initialize(self, bbox: BoundingBox) -> None:
        self.x[:4] = self.bbox_to_measurement(bbox)
        self.x[4:] = 0.0

        self._ensure_valid_dimensions()

    def to_bbox(self) -> BoundingBox:
        cx, cy, w, h = self.x[:4]

        return BoundingBox(
            x=float(cx - w / 2),
            y=float(cy - h / 2),
            w=float(w),
            h=float(h),
        )

    def predict(self, dt: float = 1.0) -> BoundingBox:
        if not np.isfinite(dt) or dt <= 0:
            raise ValueError("dt must be finite and positive")

        for i in range(4):
            self.F[i, i + 4] = dt

        self.x = self.F @ self.x

        self.P = self.F @ self.P @ self.F.T + self.Q

        self._ensure_valid_dimensions()

        return self.to_bbox()

    def update(self, bbox: BoundingBox) -> BoundingBox:
        z = self.bbox_to_measurement(bbox)

        innovation = z - self.H @ self.x

        S = self.H @ self.P @ self.H.T + self.R

        PHt = self.P @ self.H.T

        K = np.linalg.solve(S, PHt.T).T

        self.x = self.x + K @ innovation

        I = np.eye(8)

        A = I - K @ self.H

        self.P = A @ self.P @ A.T + K @ self.R @ K.T

        self._ensure_valid_dimensions()

        return self.to_bbox()

    def _ensure_valid_dimensions(self) -> None:
        for i in (2, 3):
            if self.x[i] < 1.0:
                self.x[i] = 1.0
                self.x[i + 4] = 0.0