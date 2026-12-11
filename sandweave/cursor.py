from .faults import Fault


class Cursor:
    def __init__(self, data, *, base=0, row=None):
        self.data = memoryview(data)
        self.base = base
        self.position = 0
        self.row = row

    @property
    def offset(self):
        return self.base + self.position

    @property
    def remaining(self):
        return len(self.data) - self.position

    def take(self, size):
        if size < 0 or size > self.remaining:
            raise Fault('truncated', '内容在预期边界前结束。', offset=self.offset, row=self.row)
        start = self.position
        self.position += size
        return self.data[start:self.position]

    def unpack(self, shape):
        return shape.unpack(self.take(shape.size))

    def ended(self):
        if self.remaining:
            raise Fault('trailing', '预期边界后仍有内容。', offset=self.offset, row=self.row)
