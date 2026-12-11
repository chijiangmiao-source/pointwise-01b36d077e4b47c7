from .plates import Plates
from .sample import HALF
from .words import Words


class WriterPort:
    def __init__(self, path, after):
        self.words = Words(path, after)
        self.planes = Plates(path)
        self.after = after

    def fill(self, slot, sample):
        self.planes.store(slot, 0, sample.raw[:HALF])
        self.after('plate.write.half')
        self.planes.store(slot, HALF, sample.raw[HALF:])
        self.after('plate.write.end')

    def receipt(self):
        self.after('delivered')
