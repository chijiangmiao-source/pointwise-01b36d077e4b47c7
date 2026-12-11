import struct
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
from bench.samples import raw
from darkfield.head import Head
from darkfield.station import Station
from darkfield.words import Words


class Normal(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_empty_and_repeated_exposure(self):
        station = Station(self.root)
        head = Head(station.board_path)
        self.assertIsNone(head.trigger())
        self.assertIsNone(station.compact())
        data = struct.pack('<4096H', *([65535, 0, 3, 32768] * 1024))
        station.accept(1, data)
        self.assertIsNone(head.trigger())
        self.assertEqual(station.compact(), 1)
        for _ in range(2):
            r = head.trigger().finish()
            self.assertEqual((r.number, r.raw, r.span), (1, data, 65535))
            self.assertEqual(head.last_meter.data_bytes, 8192)
        self.assertEqual(station.board_path.stat().st_size, 32832)

    def test_restart_signed_and_delivered_differ(self):
        station = Station(self.root)
        station.accept(40, raw(40))
        station.compact()
        old = station.snapshot()
        station.accept(41, raw(41))
        station = Station(self.root)
        self.assertEqual(station.snapshot().raw, raw(41))
        self.assertEqual(old.raw, raw(40))
        self.assertEqual(Head(station.board_path).trigger().finish().raw, raw(40))
        station.compact()
        self.assertEqual(Head(Station(self.root).board_path).trigger().finish().raw, raw(41))

    def test_reader_and_capture_while_press_is_stopped(self):
        half, resume = Event(), Event()
        def after(event):
            if event == 'plate.write.half' and armed:
                half.set()
                if not resume.wait(10):
                    raise TimeoutError('press still stopped')
        armed = False
        station = Station(self.root, after)
        station.accept(40, raw(40))
        station.compact()
        station.accept(41, raw(41))
        armed = True
        with ThreadPoolExecutor(max_workers=1) as pool:
            job = pool.submit(station.compact)
            try:
                self.assertTrue(half.wait(10))
                old = station.snapshot()
                station.accept(42, raw(42))
                r = Head(station.board_path).trigger().finish()
                self.assertEqual((r.number, r.raw), (40, raw(40)))
                self.assertEqual((old.raw, station.snapshot().raw), (raw(41), raw(42)))
            finally:
                resume.set()
            self.assertEqual(job.result(timeout=10), 41)
        self.assertEqual(Head(Station(self.root).board_path).trigger().finish().raw, raw(41))

    def test_exchange_between_connections(self):
        path = Station(self.root).board_path
        a = Words(path, lambda event: None)
        b = Words(path, lambda event: None)
        a.write(7, 0xffffffffffffffff)
        self.assertEqual(b.exchange(7, 17), 0xffffffffffffffff)
        self.assertEqual(a.read(7), 17)
