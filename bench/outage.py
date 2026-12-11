import os
import signal
import subprocess
import sys
from threading import Event, Thread
from darkfield.head import Head
from darkfield.station import Station
from .samples import raw


def crash_worker(root, stage, number):
    half = Event()
    resume = Event()
    armed = Event()

    def cut():
        print(f'interrupt {stage} {number}', flush=True)
        os.kill(os.getpid(), signal.SIGKILL)

    def after(event):
        if not armed.is_set():
            return
        if event == 'plate.write.half':
            half.set()
            if not resume.wait(10):
                raise TimeoutError('press not resumed')
        if stage == 'receipt' and event == 'delivered':
            cut()

    station = Station(root, after)
    station.accept(40, raw(40))
    station.compact()
    for serial in range(41, number + 1):
        station.accept(serial, raw(serial))
    before = station.snapshot()
    armed.set()
    worker = Thread(target=station.compact, daemon=True)
    worker.start()
    if not half.wait(10):
        raise RuntimeError('physical half-page write not reached')
    station.accept(number + 1, raw(number + 1))
    now = station.snapshot()
    if (before.number, before.raw) != (number, raw(number)) or (now.number, now.raw) != (number + 1, raw(number + 1)):
        raise AssertionError('station snapshot mismatch')
    if stage == 'half':
        cut()
    resume.set()
    worker.join(10)
    raise RuntimeError('receipt interrupt not reached')


def recover(root, stage, number):
    child = subprocess.run([sys.executable, '-m', 'bench.outage', str(root), stage, str(number)], capture_output=True, text=True, timeout=30)
    if child.returncode != -signal.SIGKILL or child.stdout.splitlines() != [f'interrupt {stage} {number}'] or child.stderr.strip():
        raise RuntimeError(f'fixture exit={child.returncode} stdout={child.stdout!r} stderr={child.stderr!r}')
    station = Station(root)
    opened = Head(station.board_path).trigger().finish()
    pending = station.snapshot()
    station.compact()
    station = Station(root)
    reopened = Head(station.board_path).trigger().finish()
    return opened, pending, reopened


if __name__ == '__main__':
    crash_worker(sys.argv[1], sys.argv[2], int(sys.argv[3]))
