from .view import counts


def assess(image, area, threshold):
    totals = counts(image.region(area))
    eligible = totals['measured'] + totals['unknown']
    if eligible == 0:
        verdict = 'masked'
    elif totals['measured'] * 100 >= eligible * threshold:
        verdict = 'ready'
    else:
        verdict = 'rescan'
    return {'area': area.record(), 'counts': totals, 'eligible': eligible,
            'threshold': threshold, 'verdict': verdict}
