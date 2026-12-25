import sys
from pathlib import Path
from _struct import Struct

from run_public import ROOT
from verify import check, load

BLOCKS = (1024, 1536, 2048, 3072, 4096, 6144, 8192, 12288, 16384)
WIDTHS = (5000, 20000, 65536, 80000, 320000)


def fill(n, dense=True):
    # Exact byte length, including enough extra digits to force the struct path.
    runs = 40 if dense else 0
    if (n - runs * 3) % 2:
        runs += 1
    assert n >= runs * 3
    return b'z10' * runs + b'a1' * ((n - runs * 3) // 2)


def cases():
    for limit in WIDTHS + BLOCKS:
        for n in range(limit - 1, limit + 2):
            run = b's' + str(n).encode()
            yield run + b'\n'
            yield run + b's10' * 60 + b'\n'
            yield b's10' * 60 + run + b'\n'
            yield b'z10' * 40 + run + b'a1' + run + b'\n'
    for size in BLOCKS:
        for n in (4999, 5000, 5001, 20000, 20001, 80001, 320001):
            run = b'z' + str(n).encode()
            # A long count alone in the last block, first in a dense block,
            # last before a cut and first after a cut.
            yield fill(size) + run + b'\n'
            yield fill(size) + run + fill(size - len(run)) + b'a1\n'
            yield fill(size - len(run)) + run + b's1\n'
            yield run + fill(size - len(run)) + run + b's10' * 50 + b'\n'
        for n in (1, 9, 10, 99, 100, 909, 1000, 5001, 20001, 99999, 100000, 900009):
            run = b's' + str(n).encode()
            for cut in range(len(run) + 1):
                for dense in (False, True):
                    yield fill(size - cut, dense) + run + b's1s2z10\n'
        for extra in (0, 1, 15, 16, 17, 30, 31, 32, 33, 34, 40, 48, 49, 64):
            yield b'b10' * extra + b'b1' * (size // 2) + b'b20001\n'
    # Seven decimal digits exhaust the output allowance in one pair.
    yield b'k1000000\n'
    yield b'a999999a1\n'
    yield b'x1y999999\n'
    yield b'z10' * 100000 + b'\n'
    yield b'a1' * 99999 + b'z900001\n'
    yield b'a5001b20001c80001d320001' + b's10' * 200 + b'\n'


if __name__ == '__main__':
    paths = [Path(p).resolve() for p in sys.argv[1:]] or [ROOT / 'main.py']
    programs = [(path, load(path)) for path in paths]
    assert Struct(b'4s').pack(b'aa') == b'aa\0\0'
    for i, data in enumerate(cases(), 1):
        check(data, programs)
    print(i, 'buffer and cut cases passed for', len(programs), 'programs, no NUL')
