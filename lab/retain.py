import os

symbols = b'abcdefghijklmnopqrstuvwxyz0123456789'
offsets = bytes.maketrans(symbols, bytes(range(0, 234, 9)) + bytes(10))
values = bytes.maketrans(symbols, b'\xff' * 26 + bytes(range(10)))


class Runs(dict):
    def __missing__(self, pair):
        letter, digit = divmod(pair[0] - 1, 9)
        count = digit + 1
        for c in pair[1:]:
            count = count * 10 + c
        self[pair] = run = chr(97 + letter) * count
        return run


def decode(line, keep=None):
    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little')
    pairs = packed.split(b'\xff')
    cache = Runs()
    runs = list(map(cache.__getitem__, pairs))
    runs.append('\n')
    if keep is not None:
        keep.extend((pairs, cache, runs))
    return ''.join(runs).encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
keep = []
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read(), keep)
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
