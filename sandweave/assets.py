from pathlib import Path
from .faults import Fault

ROOT = Path(__file__).resolve().parent.parent
FILES = {'/': ('web/index.html', 'text/html; charset=utf-8'),
         '/style.css': ('web/style.css', 'text/css; charset=utf-8'),
         '/desk.js': ('web/desk.js', 'text/javascript; charset=utf-8'),
         '/grid.js': ('web/grid.js', 'text/javascript; charset=utf-8'),
         '/wire.js': ('web/wire.js', 'text/javascript; charset=utf-8'),
         '/controls.js': ('web/controls.js', 'text/javascript; charset=utf-8'),
         '/result.js': ('web/result.js', 'text/javascript; charset=utf-8'),
         '/example.json': ('specimens/north.json', 'application/json; charset=utf-8'),
         '/north.swm': ('specimens/north.swm', 'application/vnd.sandweave.map'),
         '/repeat.swm': ('specimens/repeat.swm', 'application/vnd.sandweave.map')}


def file_asset(path):
    if path not in FILES:
        raise Fault('not_found', '没有此页面。', status=404)
    relative, mime = FILES[path]
    return (ROOT / relative).read_bytes(), mime
