"""Force both sides of the fourth entry's switch at exact byte cuts."""
from pathlib import Path
import sys

from verify import check, load
from run_public import ROOT


def filler(length, extra):
    # Each two-digit count adds one extra byte, so length and extra
    # must have equal parity. Include s as a literal letter too.
    assert (length - extra) % 2 == 0 and length >= 3 * extra
    return b's10' * extra + b'z1' * ((length - 3 * extra) // 2)


def cases():
    for boundary in (4096, 5000, 20000, 80000, 320000):
        for number in (boundary-1, boundary, boundary+1):
            digits = str(number).encode()
            run = b'd' + digits
            for extra in (47, 48, 49, 50, 64):
                rest = extra - len(digits) + 1
                size = 4096 + extra % 2
                body = filler(size - len(run), rest)
                yield body + run + b'd1\n'
                yield run + body + b's1\n'
                yield filler(4096, 64) + run + body + b'\n'
                yield filler(4096, 64) + run + b'\n'
                yield body + run + b'\n'
    for count in (1, 9, 10, 99, 100, 999, 1000, 5001, 20001, 99999, 100000, 320001, 900000):
        run = b's' + str(count).encode()
        for shift in range(len(run)+1):
            length = 4096 - shift
            for base in (0, 32, 40, 46, 48, 50, 64):
                prefix = filler(length, base + length % 2)
                yield prefix + run + b'd9s100d999\n'
    yield b'k1000000\n'
    yield b'd5001s20001s80001d320001' + b's10' * 64 + b'\n'
    yield b'd999000' + b's10' * 64 + b'\n'


if __name__ == '__main__':
    paths = [Path(p).resolve() for p in sys.argv[1:]] or [ROOT / 'main.py']
    programs = [(p, load(p)) for p in paths]
    for n, data in enumerate(cases(), 1):
        check(data, programs)
    print(n, 'threshold cases passed for', len(programs), 'programs')
