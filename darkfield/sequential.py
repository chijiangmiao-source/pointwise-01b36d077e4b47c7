from .sample import HALF, SIZE


class SequentialInput:
    def __init__(self, planes, slot, meter, after):
        self.planes = planes
        self.slot = slot
        self.meter = meter
        self.after = after
        self.offset = 0
        meter.begin_scan()

    def take(self):
        if self.offset == SIZE:
            raise EOFError('end of plate')
        data = self.planes.fetch(self.slot, self.offset)
        self.offset += len(data)
        self.meter.received(len(data))
        self.after('plate.read.half' if self.offset == HALF else 'plate.read.end')
        return data
