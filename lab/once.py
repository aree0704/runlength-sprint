import os
from _codecs import charmap_decode

alphabet = b'abcdefghijklmnopqrstuvwxyz'
digits = b'0123456789'
fields = b's' * 48 + digits + b's' * 198
marks = b's' * 48 + b'd' * 10 + b's' * 198
codes = bytes.maketrans(alphabet + digits[1:], bytes(range(0, 234, 9)) + bytes(range(9)))
table = [chr(c) * n for c in alphabet for n in range(1, 10)]


def decode(line, write):
    data = None
    start = 0
    last = len(line) - 1
    while start < last:
        end = min(start + 4096, last)
        while line[end] in digits:
            end += 1
        chunk = line[start:end]
        letters = chunk.translate(None, digits)
        counts = line[start+1:end+1]
        if len(counts) - 2 * len(letters) > 48:
            if data is None:
                from _struct import Struct
                from _operator import itemgetter
                data = [None] * 97 + [bytes([c]) * 5000 for c in alphabet]
            form = counts.translate(fields)
            while True:
                block = Struct(form).pack(*itemgetter(*letters)(data))
                if 0 not in block:
                    break
                data = [None] * 97 + [buf * 4 for buf in data[97:]]
            write(block)
        else:
            flags = counts.translate(marks) + b'dd'
            i = 0
            while i < len(counts):
                j = flags.index(b'dd', i)
                left = int.from_bytes(chunk[i:j:2].translate(codes), 'little')
                right = int.from_bytes(counts[i:j:2].translate(codes), 'little')
                packed = (left + right).to_bytes((j-i)//2, 'little')
                write(charmap_decode(packed, 'strict', table)[0].encode())
                if j == len(counts):
                    break
                i = flags.index(b's', j)
                write(chunk[j:j+1] * int(counts[j:i]))
                i += 1
        start = end
    write(b'\n')


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
line = open(source + '/' + name, 'rb').read()
output = open(dest + '/' + name[:-3] + '.out', 'wb', 65536)
decode(line, output.write)
output.close()
os._exit(0)
