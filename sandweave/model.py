import re
from dataclasses import dataclass

from .faults import Fault
from .geometry import Rect
from .limits import MAX_ORIGIN, MAX_REVISION

PANEL = re.compile(r'[A-Z][A-Z0-9-]{0,15}\Z')


def panel_id(value):
    if not isinstance(value, str) or not PANEL.fullmatch(value):
        raise Fault('panel', '型面号须以大写字母开头，后接大写字母、数字或连字符。')
    return value


@dataclass(frozen=True, slots=True)
class Map:
    panel: str
    revision: int
    full: Rect
    view: Rect
    excerpt: bool
    rows: tuple[tuple[int, ...], ...]

    def __post_init__(self):
        panel_id(self.panel)
        if type(self.revision) is not int or not 1 <= self.revision <= MAX_REVISION:
            raise Fault('revision', '修订号应为范围内的正整数。')
        if self.full.x > MAX_ORIGIN or self.full.y > MAX_ORIGIN:
            raise Fault('origin', '整幅起点超出允许范围。')
        if not self.full.contains(self.view) or (not self.excerpt and self.full != self.view):
            raise Fault('window', '窗口与整面坐标不一致。')
        if len(self.rows) != self.view.h or any(len(row) != self.view.w for row in self.rows):
            raise Fault('grid_shape', '读数行与窗口尺寸不一致。')
        if any(type(word) is not int or not -32768 <= word <= 32767
               for row in self.rows for word in row):
            raise Fault('depth', '读数超出有符号 16 位范围。')

    def row(self, y):
        if not self.view.y <= y < self.view.bottom:
            raise Fault('outside_view', '行位于可见窗口之外。')
        return self.rows[y - self.view.y]

    def at(self, x, y):
        if not self.view.includes(x, y):
            raise Fault('outside_view', '点位于可见窗口之外。')
        return self.row(y)[x - self.view.x]

    def region(self, rect):
        if not self.view.contains(rect):
            raise Fault('outside_view', '区域超出可见窗口。')
        left = rect.x - self.view.x
        for y in range(rect.y, rect.bottom):
            yield self.row(y)[left:left + rect.w]
