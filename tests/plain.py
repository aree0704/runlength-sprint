def decode(line):
    assert line.endswith(b'\n')
    runs = []
    letters = 0
    i = 0
    while i < len(line) - 1:
        assert 97 <= line[i] <= 122
        start = i + 1
        assert 49 <= line[start] <= 57
        i = start
        while 48 <= line[i] <= 57:
            i += 1
        count = int(line[start:i])
        letters += count
        runs.append(line[start - 1:start] * count)
    assert 1 <= len(runs) <= 100000 and letters <= 1000000
    return b''.join(runs) + b'\n'
