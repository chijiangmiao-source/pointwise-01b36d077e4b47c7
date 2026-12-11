from .durable import replace_bytes
from .record import decode, encode


class Checkpoint:
    def __init__(self, root):
        self.path = root / 'station.base'

    def read(self):
        if not self.path.exists():
            return None
        return decode(self.path.read_bytes())

    def install(self, sample):
        replace_bytes(self.path, encode(sample))
