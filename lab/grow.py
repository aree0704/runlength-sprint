import os
from _operator import itemgetter
from _struct import Struct

alphabet = b'abcdefghijklmnopqrstuvwxyz'
fields = bytes.maketrans(alphabet + b'\n', b's' * 27)


def buffers(n):
    return (None,) * 97 + tuple(bytes([c]) * n for c in alphabet)


def decode(line, write):
    fmt = line.translate(fields)
    table = buffers(5000)
    start = 0
    while start < len(line) - 1:
        end = fmt.find(b's', start + 4096)
        if end < 0:
            end = len(line) - 1
        letters = line[start:end].translate(None, b'0123456789')
        form = fmt[start+1:end+1]
        if len(letters) == 1:
            block = letters * int(form[:-1])
        else:
            select = itemgetter(*letters)
            pack = Struct(form).pack
            block = pack(*select(table))
            if 0 in block:
                table = buffers(max(20000, max(map(int, form[:-1].split(b's')))))
                block = pack(*select(table))
        write(block)
        start = end
    write(b'\n')


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    line = file.read()
with open(dest + '/' + name[:-3] + '.out', 'wb', 65536) as file:
    decode(line, file.write)
os._exit(0)
