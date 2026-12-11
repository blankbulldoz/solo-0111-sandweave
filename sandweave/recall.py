import re

from .faults import Fault
from .receipt import read_verified


def retrieve(database, digest):
    if not re.fullmatch(r'[a-f0-9]{64}', digest):
        raise Fault('digest', '原件摘要格式不符。')
    with database.session() as db:
        row = db.execute('SELECT * FROM impression WHERE digest=?', (digest,)).fetchone()
    if row is None:
        raise Fault('absent', '没有这份已确认原件。', status=404)
    read_verified(row)
    return row['wire']
