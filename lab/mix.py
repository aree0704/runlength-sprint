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


def decode(line, write=None):
    if write is None:
        parts = []
        decode(line, parts.append)
        return b''.join(parts)

    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little')
    get = Runs().__getitem__
    start = 0
    if packed.count(b'\xff', 0, 8192) < 4020:
        while start < len(packed):
            end = packed.find(b'\xff', start + 8192)
            if end < 0:
                end = len(packed)
            write(''.join(map(get, packed[start:end].split(b'\xff'))).encode())
            start = end + 1
    else:
        table = [''] * 10 + [chr(97 + i // 9) * (i % 9 + 1) for i in range(234)]
        marks = packed.translate(bytes(10) + b'\1' * 246)
        while start < len(packed):
            end = marks.find(b'\0', start)
            if end < 0:
                end = len(packed) + 1
            write(charmap_decode(packed[start:end-1:2], 'strict', table)[0].encode())
            if end > len(packed):
                break
            start = marks.find(b'\1' * 80, end)
            if start < 0:
                start = len(packed)
            write(''.join(map(get, packed[end-1:start].split(b'\xff'))).encode())
            start += 1
    write(b'\n')


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    line = file.read()
with open(dest + '/' + name[:-3] + '.out', 'wb', 65536) as file:
    decode(line, file.write)
os._exit(0)
