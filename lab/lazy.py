import os
from _codecs import charmap_decode

alphabet = b'abcdefghijklmnopqrstuvwxyz'
digits = b'0123456789'
fields = bytes.maketrans(alphabet + b'\n', b's' * 27)
flags = bytes.maketrans(digits, b'd' * 10)
offsets = bytes.maketrans(alphabet, bytes(range(0, 234, 9)))
values = bytes.maketrans(digits[1:], bytes(range(9)))
table = [chr(c) * n for c in alphabet for n in range(1, 10)]


def buffers(n):
    return [None] * 97 + [bytes([c]) * n for c in alphabet]


def decode(line, write):
    fmt = line.translate(fields)
    data = None
    start = 0
    while start < len(line) - 1:
        end = fmt.find(b's', start + 4096)
        if end < 0:
            end = len(line) - 1
        letters = line[start:end].translate(None, digits)
        form = fmt[start+1:end+1]
        if len(form) - len(letters) * 2 > 32:
            if data is None:
                from _struct import Struct
                from _operator import itemgetter
                data = buffers(5000)
            block = Struct(form).pack(*itemgetter(*letters)(data))
            if 0 in block:
                data = buffers(max(20000, max(map(int, form[:-1].split(b's')))))
                block = Struct(form).pack(*itemgetter(*letters)(data))
            write(block)
        else:
            marks = form.translate(flags) + b'dd'
            i = 0
            while i < len(form):
                j = marks.index(b'dd', i)
                left = int.from_bytes(line[start+i:start+j:2].translate(offsets))
                right = int.from_bytes(form[i:j:2].translate(values))
                codes = (left + right).to_bytes((j-i)//2)
                write(charmap_decode(codes, 'strict', table)[0].encode())
                if j == len(form):
                    break
                i = form.index(b's', j)
                write(bytes([line[start+j]]) * int(form[j:i]))
                i += 1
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
