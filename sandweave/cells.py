from .faults import Fault

# The two reserved signed words sit outside the depth interval.
UNKNOWN = -32768
MASKED = 32767


def cell_word(value):
    if value is None:
        return UNKNOWN
    if value == 'masked':
        return MASKED
    if type(value) is int and UNKNOWN < value < MASKED:
        return value
    raise Fault('depth', '深度需要有效整数、缺测值或遮罩。')


def visible(word):
    if word == UNKNOWN:
        return None
    if word == MASKED:
        return 'masked'
    return word


def status(word):
    if word == UNKNOWN:
        return 'unknown'
    if word == MASKED:
        return 'masked'
    return 'measured'
