import os


def decode(line):
    runs = []
    count = 0
    letter = b''
    for value in line:
        if value >= 97:
            runs.append(letter * count)
            letter = bytes((value,))
            count = 0
        elif value >= 48:
            count = count * 10 + value - 48
    runs.append(letter * count)
    runs.append(b'\n')
    return b''.join(runs)


source = os.getenv('MAKEFUN_INPUT_DIR', '/input')
dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
name, = os.listdir(source)
with open(source + '/' + name, 'rb') as file:
    result = decode(file.read())
with open(dest + '/' + name[:-3] + '.out', 'wb') as file:
    file.write(result)
