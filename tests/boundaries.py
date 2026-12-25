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
        # Exercise the same counts on both sides of the density decision.
        long = ''.join(c + str(n) for n in range(1, 1001)).encode()
        yield long + b'\n'
        yield padding + long + b'\n'
        yield long + padding + b'\n'
        yield (c + '1000000\n').encode()
    for i in range(8160, 8225):
        yield b'a1' * i + b'a10' * 90000 + b'\n'
        yield b'a1' * i + b'z990000\n'


if __name__ == '__main__':
    path = ROOT / 'main.py'
    programs = [(path, load(path))]
    for i, data in enumerate(cases(), 1):
        check(data, programs)
    print(i, 'boundary cases passed')
