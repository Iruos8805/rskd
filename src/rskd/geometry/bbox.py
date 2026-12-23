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

    def iou(self, other: "BoundingBox") -> float:
        ax1, ay1, ax2, ay2 = self.xyxy
        bx1, by1, bx2, by2 = other.xyxy

        left = max(ax1, bx1)
        top = max(ay1, by1)
        right = min(ax2, bx2)
        bottom = min(ay2, by2)

        intersection_width = max(0.0, right - left)
        intersection_height = max(0.0, bottom - top)

        intersection = intersection_width * intersection_height

        union = self.area + other.area - intersection

        return intersection / union