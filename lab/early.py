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


def decode(line, write):
    get = Runs().__getitem__
    digits = line[1:-1].translate(values)
    sparse = digits.count(b'\xff', 0, 8192) >= 4020
    if sparse:
        table = [''] * 10 + [chr(97 + i // 9) * (i % 9 + 1) for i in range(234)]
    start = 0
    while start < len(digits):
        end = digits.find(b'\xff', start + 24576)
        if end < 0:
            end = len(digits)
        left = int.from_bytes(line[start:end].translate(offsets), 'little')
        right = int.from_bytes(digits[start:end], 'little')
        packed = (left + right).to_bytes(end - start, 'little')
        start = end + 1
        if not sparse:
            write(''.join(map(get, packed.split(b'\xff'))).encode())
            continue
        marks = packed.translate(bytes(10) + b'\1' * 246) + b'\1\0'
        i = 0
        while i < len(packed):
            j = marks.index(b'\0', i) - 1
            write(charmap_decode(packed[i:j:2], 'strict', table)[0].encode())
            if j == len(packed):
                break
            i = marks.find(b'\1' * 80, j + 1)
            if i < 0:
                i = len(packed)
            write(''.join(map(get, packed[j:i].split(b'\xff'))).encode())
            i += 1
    write(b'\n')


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    line = file.read()
with open(dest + '/' + name[:-3] + '.out', 'wb', 65536) as file:
    decode(line, file.write)
os._exit(0)
