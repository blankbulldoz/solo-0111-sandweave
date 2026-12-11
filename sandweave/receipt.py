from hashlib import sha256

from .codec import decode
from .faults import Fault


def receipt(decoded):
    image = decoded.image
    return {'digest': decoded.digest, 'panel': image.panel, 'revision': image.revision,
            'full': image.full.record(), 'bytes': decoded.length}


def read_verified(row):
    data = row['wire']
    if sha256(data).hexdigest() != row['digest']:
        raise Fault('archive_damage', '留存原件摘要不符。', status=409)
    try:
        parsed = decode(data)
    except Fault as exc:
        raise Fault('archive_damage', '留存原件无法完整复读。', status=409) from exc
    image = parsed.image
    full = image.full
    if image.excerpt or (image.panel, image.revision, full.x, full.y, full.w, full.h) != tuple(
            row[key] for key in ('panel', 'revision', 'x', 'y', 'w', 'h')):
        raise Fault('archive_damage', '原件信息与留存记录不符。', status=409)
    return parsed
