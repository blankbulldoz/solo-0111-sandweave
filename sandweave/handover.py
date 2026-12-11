import sqlite3

from .codec import decode
from .faults import Fault
from .receipt import read_verified, receipt


def publish(database, data, expected):
    parsed = decode(data)
    image = parsed.image
    if image.excerpt:
        raise Fault('excerpt', '摘件不能作为整面确认。')
    with database.session(write=True) as db:
        existing = db.execute('SELECT * FROM impression WHERE digest=?', (parsed.digest,)).fetchone()
        if existing is not None:
            return {'receipt': receipt(read_verified(existing)), 'repeated': True}
        current = db.execute('''SELECT i.* FROM handover h JOIN impression i ON i.digest=h.digest
                                WHERE h.panel=?''', (image.panel,)).fetchone()
        actual = current['revision'] if current else 0
        if current:
            read_verified(current)
        if expected != actual or image.revision <= actual:
            raise Fault('handover_conflict', f'现行修订为 {actual}，请核对后再确认。', status=409)
        f = image.full
        if current and tuple(current[key] for key in ('x', 'y', 'w', 'h')) != (f.x, f.y, f.w, f.h):
            raise Fault('coordinate_system', '同型面的整面坐标系不能改变。', status=409)
        try:
            db.execute('INSERT INTO impression VALUES (?,?,?,?,?,?,?,?)',
                       (parsed.digest, image.panel, image.revision, f.x, f.y, f.w, f.h, data))
            db.execute('INSERT INTO handover VALUES (?,?) ON CONFLICT(panel) DO UPDATE SET digest=excluded.digest',
                       (image.panel, parsed.digest))
        except sqlite3.IntegrityError as error:
            raise Fault('handover_conflict', '交接存在冲突。', status=409) from error
    return {'receipt': receipt(parsed), 'repeated': False}
