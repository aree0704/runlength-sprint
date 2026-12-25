import os

alphabet = b'abcdefghijklmnopqrstuvwxyz'
digits = b'0123456789'
offsets = bytes.maketrans(alphabet + digits, bytes(range(0, 234, 9)) + bytes(10))
values = bytes.maketrans(alphabet + digits, b'\xff' * 26 + bytes(range(10)))


class Runs(dict):
    def __missing__(self, pair):
        letter, digit = divmod(ord(pair[0]) - 1, 9)
        count = digit + 1
        for c in pair[1:]:
            count = count * 10 + ord(c)
        self[pair] = run = chr(97 + letter) * count
        return run


def decode(line):
    # Add each letter's offset to the first digit. No sum can exceed 255.
    left = int.from_bytes(line[:-2].translate(offsets), 'little') << 8
    right = int.from_bytes(line[:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 1, 'little').decode('latin1')
    pairs = packed.split('\xff')
    return (''.join(map(Runs({'': ''}).__getitem__, pairs)) + '\n').encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
