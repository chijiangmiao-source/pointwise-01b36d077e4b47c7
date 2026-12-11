from .photometry import measure
from .sample import SIZE


class Scan:
    def __init__(self, number, stream):
        self.number = number
        self.stream = stream
        self.consumed = False

    def finish(self):
        if self.consumed:
            raise RuntimeError('exposure already consumed')
        data = bytearray()
        while len(data) < SIZE:
            data.extend(self.stream.take())
        result = measure(self.number, bytes(data))
        self.consumed = True
        return result
