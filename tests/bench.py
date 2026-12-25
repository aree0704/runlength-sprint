import argparse
import math
import os
import statistics
import sys
import tempfile
from pathlib import Path

from cases import SEEDS, dataset
from plain import decode

ROOT = Path(__file__).resolve().parents[1]
NULL = ROOT / 'tests/null.py'


def timed(program, env):
    argv = [sys.executable, '-P', '-s', str(program)]
    pid = os.posix_spawn(sys.executable, argv, env)
    _, status, usage = os.wait4(pid, 0)
    if status:
        raise RuntimeError((program, status))
    return round((usage.ru_utime + usage.ru_stime) * 1000000)


def interval(samples):
    n = len(samples)
    df = n - 1
    critical = (0, 12.706, 4.303, 3.182, 2.776, 2.571, 2.447, 2.365,
                2.306, 2.262, 2.228, 2.201, 2.179, 2.160, 2.145, 2.131,
                2.120, 2.110, 2.101, 2.093, 2.086, 2.080, 2.074, 2.069,
                2.064, 2.060, 2.056, 2.052, 2.048, 2.045, 2.042)
    t = critical[df] if df <= 30 else 1.96 + 2.5 / df
    return statistics.mean(samples), t * statistics.stdev(samples) / math.sqrt(n)


def report(label, rows):
    cols = [[n, a - n, b - n, a - b] for a, b, n in rows]
    print(f'{label:10}', ' '.join('%8.1f±%-6.1f' % interval(col) for col in zip(*cols)))


def run(args):
    if os.sched_getaffinity(0) != {args.cpu}:
        os.execvp('taskset', ['taskset', '-c', str(args.cpu), sys.executable, *sys.argv])
    programs = [args.a.resolve(), args.b.resolve(), NULL]
    lines = [(kind, path.parent, decode(path.read_bytes())) for kind, path in dataset(args.data)]
    rows = {kind: [] for kind, _, _ in lines}
    totals = []
    print(args.data, programs[:2], args.cpu, args.rounds, flush=True)
    with tempfile.TemporaryDirectory(dir=ROOT / '.work') as out:
        answer = Path(out) / 'case.out'
        for iteration in range(-1, args.rounds):
            sums = [0, 0, 0]
            for i, (name, folder, expected) in enumerate(lines):
                env = dict(os.environ, MAKEFUN_INPUT_DIR=str(folder), MAKEFUN_OUTPUT_DIR=out)
                times = [0, 0, 0]
                for j in ((0, 2, 1) if (iteration + i) % 2 else (1, 2, 0)):
                    times[j] = timed(programs[j], env)
                    sums[j] += times[j]
                    if j != 2:
                        actual = answer.read_bytes()
                        if 0 in actual or actual != expected:
                            raise ValueError((programs[j], name))
                        answer.unlink()
                if iteration >= 0:
                    rows[name].append(times)
            if iteration >= 0:
                totals.append(sums)
    print('microseconds, means ± 95% CI')
    print('kind          null              A-net            B-net             A-B')
    for name, samples in rows.items():
        report(name, samples)
    report('sum', totals)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('a', type=Path, nargs='?', default=ROOT / 'main.py')
    parser.add_argument('b', type=Path, nargs='?', default=ROOT / 'lab/second.py')
    parser.add_argument('--cpu', type=int, default=min(os.sched_getaffinity(0)))
    SEEDS['new'] = 61390721
    parser.add_argument('--data', choices=list(SEEDS), default='train')
    parser.add_argument('-n', '--rounds', type=int, default=160)
    args = parser.parse_args()
    if args.rounds < 2:
        parser.error('At least two rounds are needed for an interval')
    run(args)
