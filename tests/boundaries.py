import sys
from pathlib import Path
from run_public import ROOT
from verify import check, load


def cases():
    letters = 'abcdefghijklmnopqrstuvwxyz'
    short = ''.join(letter + str(n) for letter in letters for n in range(1, 10)).encode()
    padding = short * 40
    for n in (0, 1, 2, 62, 64, 70, 71, 72, 73, 74, 75, 144, 145, 146, 147, 148, 149, 1800):
        prefix = b'z10' * n + padding
        for suffix in (b'', b'z9', b'a10a1a10a101', b'z800000', b'a100000a9a1'):
            yield prefix + suffix + b'\n'
    for c in letters:
        long = ''.join(c + str(n) for n in range(1, 1001)).encode()
        yield long + b'\n'
        yield padding + long + b'\n'
        yield long + padding + b'\n'
        yield (c + '1000000\n').encode()
    for i in range(8160, 8225):
        yield b'a1' * i + b'a10' * 90000 + b'\n'
        yield b'a1' * i + b'z990000\n'
    # Place every width of continuation on either side of a packing cut.
    for size in (8192, 16384, 24576, 32768):
        for shift in range(-8, 9):
            n = size + shift
            head = b'a10' if n % 2 else b''
            head += b'z9' * ((n - len(head)) // 2)
            for width in range(1, 7):
                yield head + b'z' + b'8' + b'0' * (width - 1) + b'z1a1a101\n'
    # Exercise the span search near 80 bytes and the 4020 separator decision.
    for count in range(140, 161):
        for gap in range(37, 44):
            yield b'b10' * count + b'b1' * 5000 + (b'b91' + b'a1' * gap) * 30 + b'z1234\n'


if __name__ == '__main__':
    paths = [Path(p).resolve() for p in sys.argv[1:]] or [ROOT / 'main.py']
    programs = [(path, load(path)) for path in paths]
    for i, data in enumerate(cases(), 1):
        check(data, programs)
    print(i, 'boundary cases passed for', len(programs), 'programs')
