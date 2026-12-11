import os
from .durable import replace_bytes
from .record import LENGTH, decode, encode


class Journal:
    def __init__(self, root):
        self.path = root / 'capture.wal'
        if not self.path.exists():
            replace_bytes(self.path, b'')

    def replay(self):
        with self.path.open('r+b') as stream:
            while True:
                pos = stream.tell()
                frame = stream.read(LENGTH)
                if not frame:
                    return
                if len(frame) < LENGTH:
                    stream.truncate(pos)
                    os.fsync(stream.fileno())
                    return
                yield decode(frame)

    def append(self, sample):
        with self.path.open('ab') as stream:
            stream.write(encode(sample))
            stream.flush()
            os.fsync(stream.fileno())

    def restart(self, outstanding):
        data = b'' if outstanding is None else encode(outstanding)
        replace_bytes(self.path, data)
