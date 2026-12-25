import os
from _codecs import charmap_decode

symbols = b'abcdefghijklmnopqrstuvwxyz0123456789'
offsets = bytes.maketrans(symbols, bytes(range(9, 243, 9)) + bytes(10))
values = bytes.maketrans(symbols, b'\xff' * 26 + bytes(range(10)))


class Runs(dict):
    def __missing__(self, pair):
        letter, digit = divmod(pair[0] - 10, 9)
        count = digit + 1
        for c in pair[1:]:
            count = count * 10 + c
        self[pair] = run = chr(97 + letter) * count
        return run


def decode(line, keep=None):
    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little')
    cache = Runs()
    if len(packed) - 2 * packed.count(b'\xff') > 1800:
        pairs = packed.split(b'\xff')
        pieces = list(map(cache.__getitem__, pairs))
        if keep is not None:
            keep.extend((pairs, cache, pieces))
    else:
        table = [''] * 10 + [chr(97 + i // 9) * (i % 9 + 1) for i in range(234)]
        codes = packed.translate(None, b'\xff')
        marks = codes.translate(bytes(10) + b'\1' * 246)
        pieces = []
        start = 0
        while (end := marks.find(b'\0', start)) >= 0:
            pieces.append(charmap_decode(codes[start:end-1], 'strict', table)[0])
            start = end + 1
            while start < len(codes) and codes[start] < 10:
                start += 1
            pieces.append(cache[codes[end-1:start]])
        pieces.append(charmap_decode(codes[start:], 'strict', table)[0])
    pieces.append('\n')
    return ''.join(pieces).encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
keep = []
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read(), keep)
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
