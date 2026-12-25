import os
import subprocess
import sys
import tempfile
from pathlib import Path

from cases import KINDS, make
from plain import decode
from run_public import ROOT


def exercise(programs):
    work = ROOT / '.work'
    work.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        source = Path(temp) / 'input'
        output = Path(temp) / 'output'
        source.mkdir()
        output.mkdir()
        env = dict(os.environ, MAKEFUN_INPUT_DIR=str(source), MAKEFUN_OUTPUT_DIR=str(output))
        answer = output / 'my.case.out'
        for i, line in enumerate(lines(), 1):
            (source / 'my.case.in').write_bytes(line)
            expected = decode(line)
            for program in programs:
                subprocess.run([sys.executable, '-P', '-s', program], cwd=temp,
                               env=env, timeout=1.3, check=True)
                if answer.read_bytes() != expected:
                    raise ValueError((program, i))
                answer.unlink()
                assert not any(output.iterdir())
            if i % 50 == 0:
                print(i, 'lines passed for', len(programs), 'programs', flush=True)
    print('passed', i * len(programs), 'processes')


def lines():
    for seed in range(30, 60):
        for index in range(len(KINDS)):
            yield make(seed, index)
    # Sparse prefix followed by dense counts, and the reverse order.
    dense = b'z10' * 45000 + b'a100' * 2000
    sparse = b'z9' * 30000
    yield sparse + dense + b'\n'
    yield dense + sparse + b'\n'
    yield b'a1' * 99999 + b'z900001\n'
    yield b'a999999a1\n'
    yield b'z1' * 8192 + b'z1z99z999z9999z99999z800000\n'
    yield b'a1' * 8192 + b'a991808\n'


if __name__ == '__main__':
    exercise([Path(p).resolve() for p in sys.argv[1:]] or [ROOT / 'main.py'])
