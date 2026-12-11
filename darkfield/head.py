from .exposure_port import ExposurePort
from .pickup import select
from .scan import Scan


class Head:
    def __init__(self, board_path, after=None):
        self.path = board_path
        self.after = after or (lambda event: None)
        self.current = None
        self.last_meter = None

    def trigger(self):
        if self.current is not None and not self.current.consumed:
            raise RuntimeError('exposure in progress')
        port = ExposurePort(self.path, self.after)
        self.last_meter = port.meter
        item = select(port)
        if item is None:
            self.current = None
        else:
            number, slot = item
            self.current = Scan(number, port.stream(slot))
        return self.current
