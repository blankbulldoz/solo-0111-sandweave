from dataclasses import dataclass
from struct import Struct
from zlib import crc32

from .cursor import Cursor
from .faults import Fault
from .geometry import Rect
from .limits import MAX_WIRE
from .model import panel_id

MAGIC = b'SWMD'
HEADER = Struct('<4sBBB I hhHH hhHH I')
CRC = Struct('<I')


@dataclass(frozen=True, slots=True)
class Envelope:
    panel: str
    revision: int
    full: Rect
    view: Rect
    excerpt: bool
    rows: Cursor


def open_envelope(data):
    if len(data) > MAX_WIRE:
        raise Fault('wire_limit', '制件超过字节上限。', status=413)
    stream = Cursor(data)
    magic, version, flag, name_size, revision, x, y, w, h, vx, vy, vw, vh, size = stream.unpack(HEADER)
    if magic != MAGIC:
        raise Fault('magic', '文件标记与压痕图不符。', offset=0)
    if version != 1 or flag not in (0, 1):
        raise Fault('format', '无法识别的格式版本或制件类别。', offset=4)
    if not 1 <= name_size <= 16:
        raise Fault('panel', '型面号长度不合法。', offset=6)
    try:
        panel = panel_id(bytes(stream.take(name_size)).decode('ascii'))
    except UnicodeDecodeError as error:
        raise Fault('panel', '型面号含有非 ASCII 字节。', offset=HEADER.size + error.start) from error
    offset = stream.offset
    rows = stream.take(size)
    advertised, = stream.unpack(CRC)
    stream.ended()
    if crc32(stream.data[:-CRC.size]) != advertised:
        raise Fault('envelope_crc', '外封校验不符。', offset=stream.offset - CRC.size)
    full, view = Rect(x, y, w, h), Rect(vx, vy, vw, vh)
    return Envelope(panel, revision, full, view, bool(flag), Cursor(rows, base=offset))


def seal(image, rows):
    panel = image.panel.encode('ascii')
    full, view = image.full, image.view
    header = HEADER.pack(MAGIC, 1, int(image.excerpt), len(panel), image.revision,
                         full.x, full.y, full.w, full.h, view.x, view.y, view.w, view.h, len(rows))
    body = b''.join((header, panel, rows))
    if len(body) + CRC.size > MAX_WIRE:
        raise Fault('wire_limit', '制件超过字节上限。', status=413)
    return body + CRC.pack(crc32(body))
