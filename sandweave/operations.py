from . import artifact, codec, coverage, difference, gaps, view
from .faults import Fault
from .handover import publish
from .history import history
from .limits import MAX_ORIGIN, MAX_EDGE, MAX_REVISION
from .recall import retrieve
from .request import integer, require, wire
from .sourceform import rectangle, to_map

COORD_LOW, COORD_HIGH = -MAX_ORIGIN, MAX_ORIGIN + MAX_EDGE


def run_operation(operation, doc, database):
    if operation == 'mint':
        require(doc, 'source', 'mode')
        return artifact.deliver(to_map(doc['source']), doc['mode'])
    if operation == 'inspect':
        require(doc, 'wire')
        return view.describe(codec.decode(wire(doc['wire'])))
    if operation == 'point':
        require(doc, 'wire', 'x', 'y')
        parsed = codec.decode(wire(doc['wire']))
        return view.position(parsed.image, integer(doc['x'], COORD_LOW, COORD_HIGH), integer(doc['y'], COORD_LOW, COORD_HIGH))
    if operation == 'gaps':
        require(doc, 'wire', 'y')
        return gaps.gap_segments(codec.decode(wire(doc['wire'])).image, integer(doc['y'], COORD_LOW, COORD_HIGH))
    if operation == 'coverage':
        require(doc, 'wire', 'area', 'threshold')
        return coverage.assess(codec.decode(wire(doc['wire'])).image, rectangle(doc['area']), integer(doc['threshold'], 0, 100))
    if operation == 'compare':
        require(doc, 'left', 'right', 'tolerance')
        left, right = (codec.decode(wire(doc[key])).image for key in ('left', 'right'))
        return difference.compare(left, right, integer(doc['tolerance'], 0, 65533))
    if operation == 'crop':
        require(doc, 'wire', 'area', 'mode')
        return artifact.deliver(artifact.excerpt(codec.decode(wire(doc['wire'])).image, rectangle(doc['area'])), doc['mode'])
    if operation == 'publish':
        require(doc, 'wire', 'expected')
        return publish(database, wire(doc['wire']), integer(doc['expected'], 0, MAX_REVISION))
    if operation == 'recall':
        require(doc, 'digest')
        if not isinstance(doc['digest'], str):
            raise Fault('digest', '摘要须为字符串。')
        return retrieve(database, doc['digest'])
    if operation == 'history':
        require(doc, 'panel', 'before')
        return history(database, doc['panel'], integer(doc['before'], 1, MAX_REVISION + 1))
    raise Fault('operation', '没有此操作。', status=404)
