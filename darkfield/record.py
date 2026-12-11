import struct
import zlib
from .sample import Sample, SIZE

HEADER = struct.Struct('<4sQ')
CRC = struct.Struct('<I')
LENGTH = HEADER.size + SIZE + CRC.size


def encode(sample):
    body = HEADER.pack(b'DRK1', sample.number) + sample.raw
    return body + CRC.pack(zlib.crc32(body))


def decode(data):
    if len(data) != LENGTH:
        raise ValueError('incomplete station record')
    magic, number = HEADER.unpack_from(data)
    check, = CRC.unpack_from(data, LENGTH - CRC.size)
    if magic != b'DRK1' or zlib.crc32(data[:-CRC.size]) != check:
        raise ValueError('damaged station record')
    return Sample(number, data[HEADER.size:-CRC.size])
