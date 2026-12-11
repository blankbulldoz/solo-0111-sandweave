import json
from base64 import b64decode
from binascii import Error

from .faults import Fault
from .limits import MAX_JSON, MAX_WIRE


def integer(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise Fault('number', f'整数须处于 {low} 至 {high}。')
    return value


def wire(value):
    if not isinstance(value, str) or len(value) > 4 * ((MAX_WIRE + 2) // 3):
        raise Fault('wire_limit', '原件缺失或超过大小上限。', status=413)
    try:
        result = b64decode(value, validate=True)
    except (Error, ValueError) as error:
        raise Fault('base64', '原件编码不合法。') from error
    if len(result) > MAX_WIRE:
        raise Fault('wire_limit', '原件超过大小上限。', status=413)
    return result


def body(handler):
    if handler.headers.get('Content-Type', '').split(';')[0] != 'application/json':
        raise Fault('content_type', '请提交 JSON 内容。', status=415)
    lengths = handler.headers.get_all('Content-Length', [])
    if len(lengths) != 1 or handler.headers.get('Transfer-Encoding'):
        raise Fault('length', '请求长度边界不明确。', status=400)
    try:
        count = int(lengths[0])
    except ValueError as error:
        raise Fault('length', '请求缺少合法长度。', status=400) from error
    if not 0 <= count <= MAX_JSON:
        raise Fault('request_limit', '请求大小超出上限。', status=413)
    try:
        data = handler.rfile.read(count)
        if len(data) != count:
            raise Fault('length', '请求内容不完整。', status=400)
        doc = json.loads(data)
    except (UnicodeError, ValueError, RecursionError) as error:
        raise Fault('json', 'JSON 内容不完整或不合法。', status=400) from error
    if not isinstance(doc, dict):
        raise Fault('json', '请求须为对象。', status=400)
    return doc


def require(doc, *keys):
    if set(doc) != set(keys):
        raise Fault('fields', '请求字段不符合此操作。', status=400)
