from .cells import UNKNOWN


def gap_segments(image, y):
    start = None
    intervals = []
    for x, value in enumerate(image.row(y), start=image.view.x):
        if value == UNKNOWN and start is None:
            start = x
        elif value != UNKNOWN and start is not None:
            intervals.append([start, x])
            start = None
    if start is not None:
        intervals.append([start, image.view.right])
    return {'y': y, 'intervals': intervals, 'unknown': sum(right - left for left, right in intervals)}
