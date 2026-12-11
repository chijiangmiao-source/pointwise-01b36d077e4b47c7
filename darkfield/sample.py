from dataclasses import dataclass

SIZE = 8192
HALF = SIZE // 2
MAX_NUMBER = (1 << 62) - 1


@dataclass(frozen=True)
class Sample:
    number: int
    raw: bytes

    def __post_init__(self):
        if type(self.number) is not int or not 1 <= self.number <= MAX_NUMBER:
            raise ValueError('invalid sample number')
        if not isinstance(self.raw, bytes) or len(self.raw) != SIZE:
            raise ValueError('expected an 8192-byte sample')
