import inspect
import random
import sys
from pathlib import Path

from cases import KINDS, make
from plain import decode
from run_public import ROOT, run


def load(path):
    source, marker, _ = path.read_text().partition('\nsource = ')
    assert marker, path
    namespace = {}
    exec(compile(source, str(path), 'exec'), namespace)
    function = namespace['decode']
    if 'write' in inspect.signature(function).parameters:
        def collect(line):
            chunks = []
            function(line, lambda data: chunks.append(bytes(data)))
            return b''.join(chunks)
        return collect
    return function


def small():
    r = random.Random(908811)
    numbers = (1, 2, 5, 9, 10, 11, 12, 19, 20, 90, 99, 100, 101, 109, 909, 999)
    for i in range(200000):
        previous = 'a'
        pairs = []
        for j in range(r.randint(1, 13)):
            if not j or r.randrange(3):
                previous = chr(r.randrange(97, 123))
            if not j and i % 500 == 0:
                count = r.randint(1000, 999999 - 12000)
            else:
                count = r.choice(numbers) if r.randrange(2) else r.randint(1, 999)
            pairs.append(previous + str(count))
        yield (''.join(pairs) + '\n').encode()


def check(data, programs):
    expected = decode(data)
    for path, func in programs:
        answer = func(data)
        if 0 in answer:
            raise AssertionError((path, 'NUL padding', answer.index(0), data[:100]))
        if answer != expected or not isinstance(answer, bytes):
            raise AssertionError((path, data[:100], len(answer), len(expected)))


if __name__ == '__main__':
    paths = [Path(p).resolve() for p in sys.argv[1:]] or [ROOT / 'main.py']
    programs = []
    for path in paths:
        print(path.name, flush=True)
        if run(path):
            sys.exit(1)
        programs.append((path, load(path)))
    edges = [b'z1000000\n', b'a1a10a100a1000a10000a100000\n',
             b'a1' * 100000 + b'\n', b'z10' * 100000 + b'\n',
             b'z9z99z999z9999z99999z888888\n', b'z9\n', b'a1\n']
    for data in edges:
        check(data, programs)
    print(len(edges), 'edges passed', flush=True)
    for data in small():
        check(data, programs)
    print('200000 small passed', flush=True)
    for seed in range(30):
        for index in range(len(KINDS)):
            check(make(seed, index), programs)
        if seed % 5 == 4:
            print((seed + 1) * len(KINDS), 'generated passed', flush=True)
