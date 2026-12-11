from .geometry import Rect
from .model import Map
from .cells import MASKED, UNKNOWN


def source(revision=1):
    rows = [[0, None, None, 7, 'masked', 11, 12, 13],
            [1, None, 'masked', 8, 'masked', 11, 12, 14],
            [-3, -2, None, None, 9, 11, 13, 15],
            ['masked', 'masked', -2, 0, 9, None, 13, 16],
            [2, 2, 2, 0, 10, None, None, 17],
            [None, None, None, 'masked', 10, 12, 14, 18]]
    if revision >= 3:
        rows[0][1] = 2
        rows[2][4] = 15
        rows[3][6] = None
    if revision >= 5:
        rows[3][6] = 14
    return {'panel': 'NORTH-M', 'revision': revision, 'full': {'x': -4, 'y': 12, 'w': 8, 'h': 6}, 'rows': rows}


def large(pattern):
    rect = Rect(-16, 30, 256, 256)
    rows = []
    for y in range(rect.h):
        if pattern == 'sparse':
            row = [UNKNOWN if x < 112 else MASKED if x < 224 else x+y for x in range(rect.w)]
        elif pattern == 'mixed':
            row = [UNKNOWN if x % 7 == 0 else MASKED if x % 11 == 0 else (x - y) for x in range(rect.w)]
        elif pattern == 'dense':
            row = [x - y for x in range(rect.w)]
        else:
            raise ValueError('未知图面')
        rows.append(tuple(row))
    return Map('LIMIT-M', 1, rect, rect, False, tuple(rows))
