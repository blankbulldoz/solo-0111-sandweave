from .cells import MASKED, UNKNOWN, status, visible


def counts(rows):
    total = measured = masked = 0
    for row in rows:
        total += len(row)
        masked += row.count(MASKED)
        measured += len(row) - row.count(UNKNOWN) - row.count(MASKED)
    return {'measured': measured, 'masked': masked, 'unknown': total - measured - masked}


def describe(decoded):
    image = decoded.image
    return {'panel': image.panel, 'revision': image.revision, 'full': image.full.record(),
            'view': image.view.record(), 'excerpt': image.excerpt, 'bytes': decoded.length,
            'digest': decoded.digest, 'flat_rows': decoded.flat_rows, 'run_rows': decoded.run_rows,
            'counts': counts(image.rows), 'rows': [[visible(word) for word in row] for row in image.rows]}


def position(image, x, y):
    value = image.at(x, y)
    return {'x': x, 'y': y, 'status': status(value), 'value': visible(value)}
