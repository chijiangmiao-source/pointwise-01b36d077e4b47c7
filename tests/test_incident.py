import unittest
from tempfile import TemporaryDirectory
from bench.live import paused_exposure
from bench.outage import recover
from bench.samples import raw
from darkfield.head import Head
from darkfield.station import Station


class Incident(unittest.TestCase):
    def test_exposure_stopped_halfway(self):
        with TemporaryDirectory() as root:
            r, meter, latest = paused_exposure(root)
        self.assertEqual((r.number, r.span, latest.number), (40, 7, 44))
        self.assertTrue(r.raw == raw(40) and latest.raw == raw(44))
        self.assertLessEqual(meter.controls, 8)
        self.assertEqual(meter.data_bytes, 8192)

    def test_trigger_stopped_at_control_access(self):
        with TemporaryDirectory() as root:
            r, meter, latest = paused_exposure(root, 'control', 48)
        self.assertIn(r.number, range(40, 49))
        self.assertTrue(r.raw == raw(r.number))
        self.assertEqual((r.span, latest.number, meter.data_bytes), (7, 48, 8192))
        self.assertLessEqual(meter.controls, 8)

    def test_delivery_between_each_pair_of_control_accesses(self):
        with TemporaryDirectory() as root:
            station = Station(root)
            station.accept(40, raw(40))
            station.compact()
            last = 40
            def clock(event):
                nonlocal last
                if event.startswith('word.') and last < 48:
                    last += 1
                    station.accept(last, raw(last))
                    station.compact()
            head = Head(station.board_path, clock)
            r = head.trigger().finish()
            self.assertIn(r.number, range(40, last + 1))
            self.assertTrue(r.raw == raw(r.number))
            self.assertLessEqual(head.last_meter.controls, 8)
            self.assertEqual(head.last_meter.data_bytes, 8192)

    def check_cut(self, stage, target, wanted):
        with TemporaryDirectory() as root:
            r, signed, again = recover(root, stage, target)
        self.assertEqual(r.number, wanted)
        self.assertTrue(r.raw == raw(wanted), f'recovered {r.number} span={r.span}')
        self.assertEqual((signed.number, again.number), (target + 1, target + 1))
        self.assertTrue(signed.raw == raw(target + 1) and again.raw == signed.raw)

    def test_cut_after_several_captures_before_first_delivery(self):
        self.check_cut('half', 44, 40)

    def test_cut_during_adjacent_delivery(self):
        self.check_cut('half', 41, 40)

    def test_cut_after_durable_delivery(self):
        self.check_cut('receipt', 41, 41)
