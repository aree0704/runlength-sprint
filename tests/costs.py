import os
import sys
import tempfile
from time import process_time_ns

from bench import ROOT, interval
from cases import dataset
from plain import decode


def startup():
    commands = ('pass', 'import os', 'import os; from _codecs import charmap_decode',
                'import os; os._exit(0)', 'import os; import gc; gc.disable(); os._exit(0)')
    samples = [[] for _ in commands]
    for i in range(101):
        order = range(len(commands))
        for j in order if i % 2 else reversed(order):
            args = [sys.executable, '-P', '-s', '-c', commands[j]]
            pid = os.posix_spawn(sys.executable, args, os.environ)
            _, status, usage = os.wait4(pid, 0)
            assert status == 0
            if i:
                samples[j].append(1e6 * (usage.ru_utime + usage.ru_stime))
    for j, baseline in enumerate([0, 0, 1, 1, 3]):
        print(commands[j], '%.1f ± %.1f us' % interval(samples[j]),
              'delta vs', commands[baseline], '%.1f ± %.1f us' %
              interval([a - b for a, b in zip(samples[j], samples[baseline])]))


def cost(label, task, times):
    start = process_time_ns()
    for _ in range(times):
        task()
    print(label, round((process_time_ns() - start) / times / 1000, 2), 'us')


def io_tests():
    path = dict(dataset('train'))['caps']
    output = decode(path.read_bytes())
    with tempfile.TemporaryDirectory(dir=ROOT / '.work') as temp:
        name = os.path.join(temp, 'case.out')

        def raw_read():
            fd = os.open(path, os.O_RDONLY)
            data = os.read(fd, 800001)
            os.close(fd)
            return data

        def raw_write():
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            assert os.write(fd, output) == len(output)
            os.close(fd)
            os.unlink(name)

        def buffered_write():
            with open(name, 'wb') as stream:
                stream.write(output)
            os.unlink(name)

        def buffered_read():
            with open(path, 'rb') as stream:
                return stream.read()

        assert raw_read() == buffered_read()
        for task in [raw_read, buffered_read, raw_write, buffered_write]:
            cost(task.__name__, task, 500)


if __name__ == '__main__':
    startup()
    for path in [ROOT / 'main.py', ROOT / 'tests/null.py']:
        source = path.read_bytes()
        cost(path.name, lambda: compile(source, path.name, 'exec'), 2000)
    cost('getenv x2', lambda: (os.getenv('MAKEFUN_INPUT_DIR', '/input'),
                               os.getenv('MAKEFUN_OUTPUT_DIR', '/output')), 200000)
    io_tests()
