"""Profile the third decoder at block boundaries, on the tuning set only."""
import mmap
import os
import statistics
import sys
from _codecs import charmap_decode
from _operator import itemgetter
from _struct import Struct
from time import perf_counter_ns as now

from round4 import ROOT
from cases import dataset
from plain import decode as reference

program = ROOT / 'lab/third.py'
code = program.read_bytes()
exec(compile(code.partition(b'\nsource = ')[0], str(program), 'exec'))
columns = 'cut fields letters slice parse build call pack nul sparse write'.split()


def profile(line, write, overhead):
    times = [0] * len(columns)
    stamp = now()
    fmt = line.translate(fields)
    times[1] = now() - stamp - overhead
    start = 0
    data = None
    formats = set()
    selections = set()
    count = dense = 0
    while start < len(line) - 1:
        count += 1
        t = now()
        end = fmt.find(b's', start + 4096)
        if end < 0:
            end = len(line) - 1
        u = now()
        chunk = line[start:end]
        form = fmt[start+1:end+1]
        v = now()
        letters = chunk.translate(None, digits)
        w = now()
        times[0] += u - t - overhead
        times[3] += v - u - overhead
        times[2] += w - v - overhead
        if len(form) - 2 * len(letters) > 32:
            dense += 1
            formats.add(form)
            selections.add(letters)
            if data is None:
                data = [None] * 97 + [bytes([c]) * 5000 for c in alphabet]
            while True:
                t = now()
                spec = Struct(form)
                u = now()
                select = itemgetter(*letters)
                v = now()
                args = select(data)
                w = now()
                block = spec.pack(*args)
                x = now()
                short = 0 in block
                y = now()
                for j, delta in enumerate((u-t, v-u, w-v, x-w, y-x), 4):
                    times[j] += delta - overhead
                if not short:
                    break
                data = [None] * 97 + [buf * 4 for buf in data[97:]]
            t = now()
            write(block)
            times[10] += now() - t - overhead
        else:
            t = now()
            written = 0
            marks = form.translate(flags) + b'dd'
            i = 0
            while i < len(form):
                j = marks.index(b'dd', i)
                left = int.from_bytes(line[start+i:start+j:2].translate(offsets))
                right = int.from_bytes(form[i:j:2].translate(values))
                codes = (left + right).to_bytes((j-i)//2)
                output = charmap_decode(codes, 'strict', table)[0].encode()
                u = now()
                write(output)
                written += now() - u - overhead
                if j == len(form):
                    break
                i = form.index(b's', j)
                output = bytes([line[start+j]]) * int(form[j:i])
                u = now()
                write(output)
                written += now() - u - overhead
                i += 1
            times[9] += now() - t - written - overhead
            times[10] += written
        start = end
    write(b'\n')
    return times, (count, dense, dense-len(formats), dense-len(selections))


def faults(path, folder):
    env = dict(os.environ, MAKEFUN_INPUT_DIR=str(folder),
               MAKEFUN_OUTPUT_DIR=str(ROOT / '.work/r4'))
    pid = os.posix_spawn(sys.executable, [sys.executable, '-P', '-s', str(path)], env)
    _, status, usage = os.wait4(pid, 0)
    assert not status
    return usage.ru_minflt, usage.ru_majflt


def touch_cost():
    size = 256 * mmap.PAGESIZE
    samples = []
    zeros = bytes(256)
    for _ in range(150):
        with mmap.mmap(-1, size, flags=mmap.MAP_PRIVATE) as arena:
            t = now()
            arena[::mmap.PAGESIZE] = zeros
            u = now()
            arena[::mmap.PAGESIZE] = zeros
            samples.append((u - t - (now() - u)) / 256)
    return statistics.median(samples)


if __name__ == '__main__':
    scratch = ROOT / '.work/r4'
    scratch.mkdir(exist_ok=True, parents=True)
    overhead = statistics.median(-now()+now() for _ in range(10000))
    touch = touch_cost()
    print('clock ns', overhead, 'first touch ns/page', touch)
    print('microseconds', *columns, 'minor major blocks dense fmtHits argHits')
    for kind, path in dataset('tune'):
        line = path.read_bytes()
        expected = reference(line)
        rows = []
        for _ in range(61):
            with (scratch / 'profile.out').open('wb', 65536) as stream:
                row, counts = profile(line, stream.write, overhead)
            rows.append(row)
        assert (scratch / 'profile.out').read_bytes() == expected
        delta = []
        for i in range(80):
            order = [program, ROOT / 'tests/null.py']
            if i % 2:
                order.reverse()
            a, b = (faults(p, path.parent) for p in order)
            delta.append([(y-x if i % 2 else x-y) for x,y in zip(a,b)])
            assert (scratch / 'case.out').read_bytes() == expected
        print(kind, *(round(statistics.median(col)/1000, 1) for col in zip(*rows)),
              *(round(statistics.mean(col), 2) for col in zip(*delta)), *counts, flush=True)
