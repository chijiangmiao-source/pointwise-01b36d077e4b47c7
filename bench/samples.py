import struct


def raw(number):
    first = (10 * (number - 40)) % 65529
    return struct.pack('<H', first) * 2048 + struct.pack('<H', first + 7) * 2048
