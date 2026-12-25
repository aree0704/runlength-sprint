import os

spaces = bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)


def decode(line):
    letters = line.translate(None, b'0123456789\n').decode()
    counts = line.translate(spaces).decode().split()
    return (''.join([c * int(n) for c, n in zip(letters, counts)]) + '\n').encode()


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
