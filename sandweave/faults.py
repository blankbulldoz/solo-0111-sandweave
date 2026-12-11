class Fault(Exception):
    def __init__(self, code, message, *, offset=None, row=None, status=422):
        super().__init__(message)
        self.code = code
        self.message = message
        self.offset = offset
        self.row = row
        self.status = status

    def payload(self):
        result = {'code': self.code, 'message': self.message}
        if self.offset is not None:
            result['offset'] = self.offset
        if self.row is not None:
            result['row'] = self.row
        return {'error': result}
