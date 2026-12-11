import struct
from dataclasses import dataclass
from .sample import SIZE


@dataclass(frozen=True)
class Reading:
    number: int
    raw: bytes
    span: int


def measure(number, raw):
    if len(raw) != SIZE:
        raise ValueError('incomplete exposure')
    counts = struct.unpack('<4096H', raw)
    return Reading(number, raw, max(counts) - min(counts))
