"""Measure parser, byte forms, sparse expansion and compilation on CPU."""
from _codecs import charmap_decode
from _operator import itemgetter
from _struct import Struct
from statistics import median
from time import process_time_ns
from pathlib import Path
import sys

from cases import dataset
from round4 import ROOT


def cost(fn, n):
    samples = []
    for i in range(7):
        start = process_time_ns()
        for j in range(n):
            fn()
        samples.append((process_time_ns() - start) / n)
    return median(samples)


def compile_cost(paths):
    for path in paths:
        data = path.read_bytes()
        print(path.name, len(data), '10x compile ms',
              round(cost(lambda: compile(data, str(path), 'exec'), 400)/1e5, 3), flush=True)


def profile(line):
    alphabet = b'abcdefghijklmnopqrstuvwxyz'
    digits = b'0123456789'
    fields = bytes.maketrans(alphabet+b'\n', b's'*27)
    table = [chr(c)*n for c in alphabet for n in range(1,10)]
    mapping = dict(enumerate(table))
    limit = line.translate(fields).find(b's', 4096)
    block = line[:limit]
    form = line[1:limit+1].translate(fields)
    letters = block.translate(None, digits)
    size = len(letters)
    data = [None]*97 + [bytes([c])*5000 for c in alphabet]
    args = itemgetter(*letters)(data)
    shorter = form.replace(b's1s', b'ss').replace(b's1s', b'ss')
    assert Struct(shorter).pack(*args) == Struct(form).pack(*args)
    codes = bytes((letter-97)*9 + d%9 for letter,d in zip(letters, form))
    grouped = b'1s' * size
    plain = b's' * size
    marked = form.translate(bytes.maketrans(digits, b'd'*10))
    out = Struct(form).pack(*args)
    tasks = {
        'parse': lambda: Struct(form),
        'parse shortened': lambda: Struct(shorter),
        'parse implicit widths': lambda: Struct(plain),
        'parse literal ones': lambda: Struct(grouped),
        'compact': lambda: form.replace(b's1s', b'ss').replace(b's1s', b'ss'),
        'count': lambda: form.count(b's'),
        'check width': lambda: b'dddd' in marked,
        'check nul': lambda: 0 in out,
        'sparse list': lambda: charmap_decode(codes, 'strict', table)[0].encode(),
        'sparse dict': lambda: charmap_decode(codes, 'strict', mapping)[0].encode(),
        'sparse tuple': lambda: charmap_decode(codes, 'strict', values)[0].encode(),
        'sparse join': lambda: ''.join(itemgetter(*codes)(table)).encode(),
    }
    values = tuple(table)
    for prefix in b'@=<>!':
        spec = bytes([prefix]) + form
        tasks[chr(prefix)] = lambda spec=spec: Struct(spec)
    return {name: round(cost(fn, 950)/size, 2) for name,fn in tasks.items()}


if __name__ == '__main__':
    if sys.argv[1:]:
        compile_cost(map(Path, sys.argv[1:]))
    else:
        rows = {name: profile(path.read_bytes()) for name, path in dataset('tune')
                if name not in ('single','repeat','caps')}
        print('ns/pair', *rows)
        for name in rows['digit']:
            print(name, *(row[name] for row in rows.values()))
