import os
from _operator import mul

spaces = bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)


class Counts(dict):
    def __missing__(self, digits):
        self[digits] = value = int(digits)
        return value


def decode(line):
    letters = line.translate(None, b'0123456789\n').decode()
    counts = line.translate(spaces).decode().split()
    return (''.join(map(mul, letters, map(Counts().__getitem__, counts))) + '\n').encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
