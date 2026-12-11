from pathlib import Path
from threading import Lock
from .cartridge import provision
from .collection import Collection
from .delivery import Delivery
from .writer_port import WriterPort


class Station:
    def __init__(self, directory, after=None):
        root = Path(directory)
        root.mkdir(exist_ok=True, parents=True)
        self.board_path = root / 'exposure.board'
        provision(self.board_path)
        self.captures = Collection(root)
        self.delivery = Delivery(WriterPort(self.board_path, after or (lambda event: None)))
        self.press = Lock()

    def snapshot(self):
        return self.captures.snapshot()

    def accept(self, number, raw):
        return self.captures.accept(number, raw)

    def compact(self):
        with self.press:
            cut = self.captures.snapshot()
            if cut is None:
                return None
            result = self.delivery.publish(cut)
            self.captures.consolidate(cut)
            return result
