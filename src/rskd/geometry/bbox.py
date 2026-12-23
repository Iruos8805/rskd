from dataclasses import dataclass


@dataclass(frozen=True)
class BoundingBox:
    x: float
    y: float
    w: float
    h: float

    def __post_init__(self):
        if self.w <= 0 or self.h <= 0:
            raise ValueError(
                "Width and height must be positive"
            )

    @property
    def centroid(self) -> tuple[float, float]:
        return (
            self.x + self.w / 2,
            self.y + self.h / 2
        )

    @property
    def area(self) -> float:
        return self.w * self.h

    @property
    def xyxy(self) -> tuple[float, float, float, float]:
        return (
            self.x,
            self.y,
            self.x + self.w,
            self.y + self.h
        )