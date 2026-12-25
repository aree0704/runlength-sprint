import posix
from _operator import itemgetter
from _struct import Struct

alphabet = b'abcdefghijklmnopqrstuvwxyz'
fields = bytes.maketrans(alphabet + b'\n', b's' * 27)


def buffers(n):
    return [None] * 97 + [bytes([c]) * n for c in alphabet]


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
            block = Struct(form).pack(*itemgetter(*letters)(table))
            if 0 in block:
                table = buffers(max(20000, max(map(int, form[:-1].split(b's')))))
                block = Struct(form).pack(*itemgetter(*letters)(table))
        write(block)
        start = end
    write(b'\n')


def send(data):
    while data:
        data = data[posix.write(output, data):]


source = posix.environ.get(b'MAKEFUN_INPUT_DIR', b'/input')
dest = posix.environ.get(b'MAKEFUN_OUTPUT_DIR', b'/output')
name, = posix.listdir(source)
reader = posix.open(source + b'/' + name, posix.O_RDONLY)
size = posix.fstat(reader).st_size
line = posix.read(reader, size)
while len(line) < size:
    line += posix.read(reader, size - len(line))
posix.close(reader)
output = posix.open(dest + b'/' + name[:-3] + b'.out', posix.O_WRONLY | posix.O_CREAT | posix.O_TRUNC, 0o644)
decode(line, send)
posix.close(output)
posix._exit(0)
