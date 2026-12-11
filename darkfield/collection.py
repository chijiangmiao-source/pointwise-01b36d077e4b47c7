from threading import Lock
from .checkpoint import Checkpoint
from .journal import Journal
from .sample import Sample


class Collection:
    def __init__(self, root):
        self.lock = Lock()
        self.base = Checkpoint(root)
        self.log = Journal(root)
        self.latest = self.base.read()
        for sample in self.log.replay():
            if self.latest is None or sample.number > self.latest.number:
                self.latest = sample

    def accept(self, number, raw):
        sample = Sample(number, bytes(raw))
        with self.lock:
            if self.latest is not None and number <= self.latest.number:
                raise ValueError('sample number must increase')
            self.log.append(sample)
            self.latest = sample
        return number

    def snapshot(self):
        with self.lock:
            return self.latest

    def consolidate(self, cut):
        self.base.install(cut)
        with self.lock:
            tail = self.latest if self.latest.number > cut.number else None
            self.log.restart(tail)
