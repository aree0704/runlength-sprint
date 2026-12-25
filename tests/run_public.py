import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / 'tests/examples'


def run(program):
    inputs = sorted((EXAMPLES / 'input').glob('*.in'))
    if len(inputs) != 6 or any(not (EXAMPLES / 'reference' / p.with_suffix('.out').name).is_file()
                               for p in inputs):
        print('Copy KIT/examples/input/*.in to tests/examples/input/ and '
              'KIT/examples/reference/*.out to tests/examples/reference/.')
        return 1
    work = ROOT / '.work'
    work.mkdir(exist_ok=True)
    output = Path(os.getenv('MAKEFUN_OUTPUT_DIR', ROOT / 'out')).resolve()
    output.mkdir(parents=True, exist_ok=True)
    errors = 0
    for source in inputs:
        with tempfile.TemporaryDirectory(dir=work) as temp:
            folder = Path(temp) / 'input'
            dest = Path(temp) / 'output'
            folder.mkdir()
            dest.mkdir()
            (folder / source.name).write_bytes(source.read_bytes())
            env = dict(os.environ, MAKEFUN_INPUT_DIR=str(folder), MAKEFUN_OUTPUT_DIR=str(dest))
            name = source.with_suffix('.out').name
            try:
                subprocess.run([sys.executable, '-P', '-s', program], cwd=work,
                               env=env, check=True, timeout=1.3)
                actual = (dest / name).read_bytes()
                passed = 0 not in actual and actual == (EXAMPLES / 'reference' / name).read_bytes()
                if passed:
                    try:
                        os.replace(dest / name, output / name)
                    except OSError:
                        (output / name).write_bytes(actual)
            except (OSError, subprocess.SubprocessError) as error:
                print(error)
                passed = False
            print(source.stem, 'ok' if passed else 'FAILED')
            errors += not passed
    return int(errors != 0)


if __name__ == '__main__':
    sys.exit(run(Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / 'main.py'))
