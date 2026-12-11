from .meter import Meter
from .plates import Plates
from .sequential import SequentialInput
from .words import Words


class ExposurePort:
    def __init__(self, path, after):
        self.after = after
        self.words = Words(path, after)
        self.planes = Plates(path)
        self.meter = Meter()

    def read(self, index):
        self.meter.control()
        return self.words.read(index)

    def write(self, index, value):
        self.meter.control()
        self.words.write(index, value)

    def exchange(self, index, value):
        self.meter.control()
        return self.words.exchange(index, value)

    def stream(self, slot):
        return SequentialInput(self.planes, slot, self.meter, self.after)
