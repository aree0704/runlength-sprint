import os
from _codecs import charmap_decode

symbols = b'abcdefghijklmnopqrstuvwxyz0123456789'
offsets = bytes.maketrans(symbols, bytes(range(9, 243, 9)) + bytes(10))
values = bytes.maketrans(symbols, b'\xff' * 26 + bytes(range(10)))
letters = ' ' * 10 + ''.join(chr(i) * 9 for i in range(97, 123))
counts = bytes(10) + bytes(range(1, 10)) * 26


class Runs(dict):
    def __missing__(self, pair):
        code = pair[0]
        count = counts[code]
        for c in pair[1:]:
            count = count * 10 + c
        self[pair] = run = letters[code] * count
        return run


def decode(line):
    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little')
    get = Runs().__getitem__
    start = 0
    sparse = packed.count(b'\xff', 0, 8192) >= 4020
    if sparse:
        table = [c * n for c, n in zip(letters, counts)]
        marks = packed.translate(bytes(10) + b'\1' * 246) + b'\1\0'
    while start < len(packed):
        if sparse:
            pivot = marks.index(b'\0', start)
            yield charmap_decode(packed[start:pivot-1:2], 'strict', table)[0]
            start = pivot - 1
            if start == len(packed):
                break
            end = marks.find(b'\1' * 80, pivot)
        else:
            end = packed.find(b'\xff', start + 8192)
        if end < 0:
            end = len(packed)
        yield ''.join(map(get, packed[start:end].split(b'\xff')))
        start = end + 1
    yield '\n'


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    line = file.read()
with open(dest + '/' + name[:-3] + '.out', 'w', 65536, encoding='utf-8') as file:
    file.writelines(decode(line))
os._exit(0)
