import os
from .durable import sync_directory
from .sample import SIZE

CONTROL_BYTES = 64
BOARD_BYTES = CONTROL_BYTES + 4 * SIZE


def provision(path):
    try:
        fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        if path.stat().st_size != BOARD_BYTES:
            raise OSError('wrong board geometry')
        return
    try:
        os.ftruncate(fd, BOARD_BYTES)
        os.fsync(fd)
    finally:
        os.close(fd)
    sync_directory(path.parent)


def plane_address(slot, offset):
    if slot not in range(4) or not 0 <= offset < SIZE:
        raise ValueError('outside board')
    return CONTROL_BYTES + slot * SIZE + offset
