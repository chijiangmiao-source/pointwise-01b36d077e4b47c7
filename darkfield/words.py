import fcntl
import os
import struct

WORD = struct.Struct('<Q')


class Words:
    def __init__(self, path, after):
        self.path = path
        self.after = after

    def access(self, action, index, value=None):
        if index not in range(8) or action not in ('read', 'write', 'exchange'):
            raise ValueError('invalid control access')
        encoded = None if action == 'read' else WORD.pack(value)
        fd = os.open(self.path, os.O_RDWR)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            offset = index * WORD.size
            old = None
            if action != 'write':
                old, = WORD.unpack(os.pread(fd, WORD.size, offset))
            if encoded is not None:
                if os.pwrite(fd, encoded, offset) != WORD.size:
                    raise OSError('short control write')
                os.fsync(fd)
        finally:
            os.close(fd)
        self.after('word.' + action)
        return old

    def read(self, index):
        return self.access('read', index)

    def write(self, index, value):
        self.access('write', index, value)

    def exchange(self, index, value):
        return self.access('exchange', index, value)
