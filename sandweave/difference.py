from .cells import status
from .faults import Fault


PREVIEW = 24


def compare(left, right, tolerance):
    if left.panel != right.panel or left.full != right.full:
        raise Fault('coordinate_system', '仅能对读同型面和同整面坐标系。')
    area = left.view.overlap(right.view)
    if area is None:
        raise Fault('no_overlap', '两个可见窗口没有重叠。')
    counts = {'both_measured': 0, 'over_limit': 0, 'changed_state': 0, 'same_unread': 0}
    worst = None
    examples = []
    for y, (a, b) in enumerate(zip(left.region(area), right.region(area)), start=area.y):
        for x, (first, second) in enumerate(zip(a, b), start=area.x):
            first_status, second_status = status(first), status(second)
            if first_status == second_status == 'measured':
                counts['both_measured'] += 1
                delta = second - first
                if worst is None or abs(delta) > abs(worst['delta']):
                    worst = {'x': x, 'y': y, 'delta': delta}
                if abs(delta) > tolerance:
                    counts['over_limit'] += 1
                    if len(examples) < PREVIEW:
                        examples.append({'x': x, 'y': y, 'delta': delta})
            elif first_status != second_status:
                counts['changed_state'] += 1
                if len(examples) < PREVIEW:
                    examples.append({'x': x, 'y': y, 'before': first_status, 'after': second_status})
            else:
                counts['same_unread'] += 1
    return {'panel': left.panel, 'left_revision': left.revision, 'right_revision': right.revision,
            'area': area.record(), 'counts': counts, 'worst': worst, 'examples': examples}
