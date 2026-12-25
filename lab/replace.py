import os

symbols = b'abcdefghijklmnopqrstuvwxyz0123456789'
offsets = bytes.maketrans(symbols, bytes(range(9, 243, 9)) + bytes(10))
values = bytes.maketrans(symbols, b'\xff' * 26 + bytes(range(10)))


class Runs(dict):
    def __missing__(self, pair):
        letter, digit = divmod(pair[0] - 10, 9)
        count = digit + 1
        for c in pair[1:]:
            count = count * 10 + c
        self[pair] = run = chr(97 + letter) * count
        return run


def decode(line):
    # A count of one is complete only if followed by a letter or LF.
    # Insert a separator at letters, then remove those exact counts.
    left = int.from_bytes(line[:-2].translate(offsets), 'little')
    right = int.from_bytes(line[1:-1].translate(values), 'little')
    packed = (left + right).to_bytes(len(line) - 2, 'little') + b'\xff'
    # Replace each common complete pair by its letter in a reserved alphabet.
    text = packed.decode('latin1')
    symbols = {}
    for i in range(26):
        symbol = chr(256 + i)
        text = text.replace(chr(10 + i * 9) + '\xff', symbol + '\xff')
        symbols[symbol] = chr(97 + i)
    cache = Runs()
    pieces = []
    for pair in text[:-1].split('\xff'):
        pieces.append(symbols.get(pair) or cache[pair.encode('latin1')])
    pieces.append('\n')
    return ''.join(pieces).encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
os._exit(0)
