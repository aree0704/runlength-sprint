import os
import sys
from bench import interval


def command_cpu(source):
    args = [sys.executable, '-P', '-s', '-c', source]
    pid = os.posix_spawn(sys.executable, args, os.environ)
    _, status, usage = os.wait4(pid, 0)
    assert status == 0
    return (usage.ru_utime + usage.ru_stime) * 1e6


if __name__ == '__main__':
    tests = ('pass', 'import os', 'import os; os._exit(0)', 'import posix; posix._exit(0)',
             'import os, struct; os._exit(0)', 'import os, _struct; os._exit(0)',
             'import os, operator; os._exit(0)', 'import os, _operator; os._exit(0)',
             'import os; from _struct import Struct; from _operator import itemgetter; os._exit(0)')
    rows = [[] for _ in tests]
    for i in range(301):
        order = range(len(tests))
        for j in order if i % 2 else reversed(order):
            elapsed = command_cpu(tests[j])
            if i:
                rows[j].append(elapsed)
    for i, cmd in enumerate(tests):
        ref = 0 if i <= 2 else 2
        delta = [a - b for a,b in zip(rows[i], rows[ref])]
        print(cmd, 'us %.1f ± %.1f' % interval(rows[i]),
              'delta vs', ref, '%.1f ± %.1f' % interval(delta))
