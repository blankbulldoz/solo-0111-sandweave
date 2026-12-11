from . import codec
from .faults import Fault
from .model import Map


def deliver(image, mode):
    result = codec.encode(image, mode)
    if codec.decode(result).image != image:
        raise Fault('readback', '成品复读与源表不同。', status=500)
    return result


def excerpt(image, area):
    return Map(image.panel, image.revision, image.full, area, True, tuple(image.region(area)))
