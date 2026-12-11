from .limits import PAGE_SIZE
from .model import panel_id


def history(database, panel, before):
    panel_id(panel)
    with database.session() as db:
        db.execute('BEGIN')
        current = db.execute('''SELECT i.revision FROM handover h JOIN impression i ON i.digest=h.digest
                                WHERE h.panel=?''', (panel,)).fetchone()
        rows = db.execute('''SELECT digest,revision,length(wire) AS bytes FROM impression
                             WHERE panel=? AND revision<? ORDER BY revision DESC LIMIT ?''',
                          (panel, before, PAGE_SIZE + 1)).fetchall()
    records = [dict(row) for row in rows[:PAGE_SIZE]]
    return {'panel': panel, 'current': current['revision'] if current else None, 'records': records,
            'next_before': records[-1]['revision'] if len(rows) > PAGE_SIZE else None}
