import os
from .cartridge import plane_address
from .sample import HALF


class Plates:
    def __init__(self, path):
        self.path = path

    def fetch(self, slot, offset):
        if offset not in (0, HALF):
            raise ValueError('invalid read position')
        fd = os.open(self.path, os.O_RDONLY)
        try:
            data = os.pread(fd, HALF, plane_address(slot, offset))
            if len(data) != HALF:
                raise OSError('short board read')
            return data
        finally:
            os.close(fd)

    def store(self, slot, offset, data):
        if offset not in (0, HALF) or len(data) != HALF:
            raise ValueError('invalid plate transfer')
        fd = os.open(self.path, os.O_RDWR)
        try:
            if os.pwrite(fd, data, plane_address(slot, offset)) != HALF:
                raise OSError('short board write')
            os.fsync(fd)
        finally:
            os.close(fd)
