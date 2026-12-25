from _struct import Struct, pack
from _operator import itemgetter
from statistics import median
from time import process_time_ns
from cases import dataset


def measure(fn, n=1500):
    samples = []
    for _ in range(5):
        start = process_time_ns()
        for _ in range(n):
            fn()
        samples.append((process_time_ns() - start) / n)
    return median(samples)


def profile(line):
    alphabet = b'abcdefghijklmnopqrstuvwxyz'
    fields = bytes.maketrans(alphabet + b'\n', b's' * 27)
    buffers = (None,) * 97 + tuple(bytes([c]) * 5000 for c in alphabet)
    stop = line.translate(fields).find(b's', 4096)
    data = line[:stop]
    fmt = line[1:stop+1].translate(fields)
    letters = data.translate(None, b'0123456789')
    indices = tuple(letters)
    getter = itemgetter(*letters)
    args = getter(buffers)
    record = Struct(fmt)
    block = record.pack(*args)
    target = bytearray(len(block))
    tasks = {
        'extract': lambda: data.translate(None, b'0123456789'),
        'format': lambda: data.translate(fields),
        'tuple': lambda: tuple(letters),
        'create getter': lambda: itemgetter(*indices),
        'apply getter': lambda: getter(buffers),
        'select': lambda: itemgetter(*letters)(buffers),
        'map': lambda: tuple(map(buffers.__getitem__, letters)),
        'comp': lambda: tuple([buffers[x] for x in letters]),
        'compile': lambda: Struct(fmt),
        'pack': lambda: record.pack(*args),
        'pack into': lambda: record.pack_into(target, 0, *args),
        'cached': lambda: pack(fmt, *args),
        'compile+pack': lambda: Struct(fmt).pack(*args),
        'select+compile+pack': lambda: Struct(fmt).pack(*itemgetter(*letters)(buffers)),
        'nul': lambda: 0 in block,
    }
    return {name: round(measure(fn) / len(letters), 2) for name, fn in tasks.items()}


if __name__ == '__main__':
    results = {name: profile(path.read_bytes()) for name, path in dataset('train')
               if name in ('digit', 'double', 'few', 'ones', 'tail', 'zeros')}
    print('ns per pair', *results)
    for label in results['ones']:
        print(label, *(values[label] for values in results.values()))
