"""Paired measurements on the two long public examples."""
import os
import tempfile
from pathlib import Path
from bench import NULL, ROOT, report, timed
from run_public import EXAMPLES

if __name__ == '__main__':
    programs = (ROOT / 'main.py', ROOT / 'lab/third.py', NULL)
    for file in sorted((EXAMPLES / 'input').glob('p*.in')):
        expected = (EXAMPLES / 'reference' / file.with_suffix('.out').name).read_bytes()
        with tempfile.TemporaryDirectory(dir=ROOT / '.work') as work:
            source = Path(work) / 'input'
            source.mkdir()
            (source / file.name).write_bytes(file.read_bytes())
            answer = Path(work) / file.with_suffix('.out').name
            env = dict(os.environ, MAKEFUN_INPUT_DIR=str(source), MAKEFUN_OUTPUT_DIR=work)
            samples = []
            for i in range(-1, 160):
                row = [0, 0, 0]
                for j in ((0, 2, 1) if i % 2 else (1, 2, 0)):
                    row[j] = timed(programs[j], env)
                    if j != 2:
                        assert answer.read_bytes() == expected
                        answer.unlink()
                if i >= 0:
                    samples.append(row)
            report(file.stem, samples)
