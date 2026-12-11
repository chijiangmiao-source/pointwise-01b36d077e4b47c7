from dataclasses import dataclass
from .sample import SIZE


@dataclass
class Meter:
    controls: int = 0
    data_bytes: int = 0
    selected: bool = False

    def control(self):
        self.controls += 1
        if self.selected or self.controls > 8:
            raise RuntimeError('exposure control window exhausted')

    def begin_scan(self):
        if self.selected:
            raise RuntimeError('second plate on one trigger')
        self.selected = True

    def received(self, length):
        self.data_bytes += length
        if not self.selected or self.data_bytes > SIZE:
            raise RuntimeError('exposure transfer exceeds window')
