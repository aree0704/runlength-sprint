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


def decode(line):
    global pieces, pairs
    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little')
    cache = Runs()
    density = packed.count(b'\xff', 0, 16384)
    pieces = []
    if density < 7500 and len(packed) > 16384:
        # Split 1..9 into parts no larger than five. Reserve four slots for 10..13.
        a = bytearray(256)
        b = bytearray(256)
        b[:4] = range(5, 9)
        table = ['']
        for letter in range(26):
            base = 9 * letter
            for digit in range(1, 10):
                code = base + 9 + digit
                q = (digit + 1) // 2
                a[code] = base + q
                b[code] = base + digit - q if digit > 1 else 0
            table.extend(chr(97 + letter) * n for n in (1, 2, 3, 4, 5, 10, 11, 12, 13))
        raw = b'\xff' + packed + b'\xff'
        x = int.from_bytes(raw[:-1].translate(a), 'little')
        y = int.from_bytes(raw[1:].translate(b), 'little')
        codes = (x + y).to_bytes(len(raw) - 1, 'little')
        # Two adjacent marks mean an extra digit after something other than 1.
        marks = raw.translate(bytes(4) + b'X' * 6 + (b'1' + bytes(8)) * 26 + b'1' * 12)
        marks = marks.replace(b'\0\0', b'XX')
        start = 0
        while (pos := marks.find(b'X', start)) >= 0:
            end = raw.rfind(b'\xff', start, pos)
            pieces.append(charmap_decode(codes[start:end], 'strict', table)[0])
            start = raw.find(b'\xff', pos)
            pieces.append(cache[raw[end+1:start]])
        pieces.append(charmap_decode(codes[start:], 'strict', table)[0])
    elif density < 8120:
        pairs = packed.split(b'\xff')
        pieces = list(map(cache.__getitem__, pairs))
    else:
        table = [''] * 10 + [chr(97 + i // 9) * (i % 9 + 1) for i in range(234)]
        codes = packed.translate(None, b'\xff')
        marks = codes.translate(bytes(10) + b'\1' * 246)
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
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
