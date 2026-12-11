from concurrent.futures import ThreadPoolExecutor
from threading import Event
from darkfield.head import Head
from darkfield.station import Station
from .samples import raw


def paused_exposure(root, pause_at='plate.read.half', final=44):
    entered = Event()
    resume = Event()

    def after(event):
        matches = event.startswith('word.') if pause_at == 'control' else event == pause_at
        if matches and not entered.is_set():
            entered.set()
            if not resume.wait(10):
                raise TimeoutError('exposure was not resumed')

    station = Station(root)
    station.accept(40, raw(40))
    station.compact()
    head = Head(station.board_path, after)

    def expose():
        return head.trigger().finish()

    with ThreadPoolExecutor(max_workers=1) as pool:
        task = pool.submit(expose)
        try:
            if not entered.wait(10):
                raise RuntimeError('read pause not reached')
            for number in range(41, final + 1):
                station.accept(number, raw(number))
                if station.compact() != number:
                    raise AssertionError('wrong delivered sample')
        finally:
            resume.set()
        reading = task.result(timeout=10)
    meter = head.last_meter
    latest = head.trigger().finish()
    return reading, meter, latest
