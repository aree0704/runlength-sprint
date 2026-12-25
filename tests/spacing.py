"""Explore distance between consecutive long counts as a routing signal."""
from _codecs import charmap_decode
from _operator import itemgetter
from _struct import Struct
from time import process_time_ns
from statistics import median

from round4 import ROOT
from cases import dataset
from plain import decode as reference

alphabet = b'abcdefghijklmnopqrstuvwxyz'
digits = b'0123456789'
fields = bytes.maketrans(alphabet + b'\n', b's' * 27)
flags = bytes.maketrans(digits, b'd' * 10)
offsets = bytes.maketrans(alphabet, bytes(range(0, 234, 9)))
values = bytes.maketrans(digits[1:], bytes(range(9)))
table = [chr(c) * n for c in alphabet for n in range(1, 10)]


def explore(line, write, distance, size):
    data = None
    start = 0
    while start < len(line) - 1:
        end = min(start + size, len(line) - 1)
        while line[end] in digits:
            end += 1
        form = line[start+1:end+1].translate(fields)
        letters = line[start:end].translate(None, digits)
        if len(form) - 2 * len(letters) <= 32:
            marks = form.translate(flags) + b'dd'
            i = 0
            while i < len(form):
                j = marks.index(b'dd', i)
                if j - i < distance and j < len(form):
                    stop = form.index(b's', j) + 1
                    if marks.find(b'dd', stop, min(stop + distance, len(form))) >= 0:
                        break
                if j > i:
                    left = int.from_bytes(line[start+i:start+j:2].translate(offsets))
                    right = int.from_bytes(form[i:j:2].translate(values))
                    codes = (left + right).to_bytes((j-i)//2)
                    write(charmap_decode(codes, 'strict', table)[0].encode())
                if j == len(form):
                    i = j
                    break
                i = form.index(b's', j)
                write(bytes([line[start+j]]) * int(form[j:i]))
                i += 1
            if i:
                start += i
                continue
        if data is None:
            data = [None] * 97 + [bytes([c]) * 5000 for c in alphabet]
        block = Struct(form).pack(*itemgetter(*letters)(data))
        while 0 in block:
            data = [None] * 97 + [buf * 4 for buf in data[97:]]
            block = Struct(form).pack(*itemgetter(*letters)(data))
        write(block)
        start = end
    write(b'\n')


if __name__ == '__main__':
    lines = {name: path.read_bytes() for name, path in dataset('tune')
             if name in ('digit','repeat','caps','stretches')}
    print('size gap', *lines, 'sum', flush=True)
    for size in (1536, 2048, 3072, 4096, 6144, 8192):
        for gap in (0, 48, 96, 192, 320, 512, 768, 1024):
            row = []
            for data in lines.values():
                chunks = []
                explore(data, chunks.append, gap, size)
                assert b''.join(chunks) == reference(data)
                samples = []
                for i in range(80):
                    t = process_time_ns()
                    explore(data, len, gap, size)
                    samples.append((process_time_ns()-t)/1e6)
                row.append(median(samples))
            print(size, gap, *(round(t,3) for t in row), round(sum(row),3), flush=True)
