from dataclasses import dataclass

from .faults import Fault
from .limits import MAX_EDGE, MAX_ORIGIN


@dataclass(frozen=True, slots=True)
class Rect:
    x: int
    y: int
    w: int
    h: int

    def __post_init__(self):
        if any(type(v) is not int for v in (self.x, self.y, self.w, self.h)):
            raise Fault('rectangle', '矩形需要四个整数。')
        if not (1 <= self.w <= MAX_EDGE and 1 <= self.h <= MAX_EDGE):
            raise Fault('rectangle', '矩形边长必须在 1 至 256 之间。')
        if not (-MAX_ORIGIN <= self.x < self.right <= MAX_ORIGIN + MAX_EDGE
                and -MAX_ORIGIN <= self.y < self.bottom <= MAX_ORIGIN + MAX_EDGE):
            raise Fault('rectangle', '矩形坐标超出允许范围。')

    @property
    def right(self):
        return self.x + self.w

    @property
    def bottom(self):
        return self.y + self.h

    def includes(self, x, y):
        return self.x <= x < self.right and self.y <= y < self.bottom

    def contains(self, other):
        return self.includes(other.x, other.y) and self.includes(other.right - 1, other.bottom - 1)

    def overlap(self, other):
        x, y = max(self.x, other.x), max(self.y, other.y)
        right, bottom = min(self.right, other.right), min(self.bottom, other.bottom)
        if x >= right or y >= bottom:
            return None
        return Rect(x, y, right - x, bottom - y)

    def record(self):
        return {'x': self.x, 'y': self.y, 'w': self.w, 'h': self.h}
