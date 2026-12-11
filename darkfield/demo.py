import argparse
from tempfile import TemporaryDirectory
from bench.live import paused_exposure
from bench.outage import recover
from bench.samples import raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory() as root:
        result, meter, latest = paused_exposure(root)
    print(f'exposure={result.number} first={int.from_bytes(result.raw[:2], "little")} last={int.from_bytes(result.raw[-2:], "little")} span={result.span} latest={latest.number}', flush=True)
    print(f'controls={meter.controls} sequential_bytes={meter.data_bytes}', flush=True)
    if result.number != 40 or latest.number != 44 or latest.raw != raw(44):
        raise AssertionError('unexpected exposure identity or latest plate')
    expected = raw(40)
    correct = result.raw == expected and result.span == 7
    incident = result.raw == expected[:4096] + raw(44)[4096:] and result.span == 47
    if not (correct or incident) or not (meter.controls <= 8 and meter.data_bytes == 8192):
        raise AssertionError('unexpected exposure result or transfer size')
    for stage, wanted in [('half', 40), ('receipt', 41)]:
        with TemporaryDirectory() as root:
            opened, pending, reopened = recover(root, stage, 41)
        print(f'cut={stage} recovered={opened.number} span={opened.span} signed={pending.number} redelivered={reopened.number}', flush=True)
        if opened.number != wanted or opened.raw != raw(wanted) or pending.raw != raw(42) or reopened.number != 42 or reopened.raw != raw(42):
            raise AssertionError('outage readback mismatch')
    if incident:
        print('DARKFIELD_MIXED_40_44', flush=True)
        return 1 if args.check else 0
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
