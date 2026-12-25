import random
from pathlib import Path

KINDS = ('single', 'ones', 'digit', 'double', 'tail', 'repeat', 'few',
         'zeros', 'stretches', 'caps')
SIZES = (1, 100000, 100000, 84000, 84000, 100000, 100000, 100000, 100000, 100000)
SEEDS = {'train': 1234401, 'hold': 9786329, 'fresh': 8165317, 'variant': 3041927}
ZERO = [i for i in range(10, 501) if '0' in str(i)]


def counts(r, kind, n, variant=False):
    draw = r.randint
    if kind == 'single':
        return [r.choice((1, 9, 100, 9999, 1000000))]
    if kind == 'tail':
        return [min(20000, int(1 / (1 - r.random()))) for _ in range(n)]
    if kind == 'stretches':
        result = []
        while len(result) < n:
            result.extend(draw(1, 3) for _ in range(draw(500, 4000)))
            result.extend(draw(20, 400) for _ in range(draw(20, 120)))
        return result[:n]
    if kind == 'caps':
        result = [draw(1, 9) for _ in range(n)]
        weights = [draw(1, 5000) for _ in range(300)]
        weights[0] = 10
        total = sum(weights)
        left = 1000000 - sum(result)
        for i, weight in zip(r.sample(range(n), 300), weights):
            add = left * weight // total
            result[i] += add
            left -= add
            total -= weight
        return result
    if kind == 'ones':
        result = [1 if r.random() < .9 else draw(2, 60) for _ in range(n)]
        rare = (100, 5000, 48)
    elif kind == 'digit':
        result = [draw(1, 9) for _ in range(n)]
        rare = (10, 3000, 40)
    elif kind == 'double':
        result = [draw(10, 13) if r.random() < .95 else draw(1, 9) for _ in range(n)]
        rare = (100, 3000, 16)
    elif kind == 'repeat':
        result = [draw(1, 6) for _ in range(n)]
        rare = (10, 5000, 60)
    elif kind == 'few':
        result = [draw(1, 12) for _ in range(n)]
        rare = (100, 5000, 40)
    elif kind == 'zeros':
        result = [draw(1, 9) for _ in range(n)]
        fraction = .06 if variant else .2
        for i in r.sample(range(n), n // 20):
            result[i] = r.choice(ZERO if r.random() < fraction else ZERO[:9])
        rare = (1, 4, 8)
    else:
        raise ValueError(kind)
    for i in r.sample(range(n), rare[2]):
        result[i] = draw(*rare[:2]) * (1000 if kind == 'zeros' else 1)
    return result


def make(seed, index, variant=False):
    kind, n = KINDS[index], SIZES[index]
    r = random.Random(seed * 100 + index)
    for _ in range(100):
        values = counts(r, kind, n, variant)
        if n == 1 or (497000 <= sum(values) <= 1000000 and 1 in values
                      and any(10 <= v < 100 for v in values) and max(values) >= 100):
            break
    else:
        raise ValueError((kind, seed))
    alphabet = 'abcdefghijklmnopqrstuvwxyz'
    common = ''.join(r.sample(alphabet, 3))
    share = .95 if variant else .99
    previous = ''
    parts = []
    for count in values:
        if kind == 'repeat' and previous and r.random() < .5:
            letter = previous
        else:
            pool = common if kind == 'few' and r.random() < share else alphabet
            letter = r.choice(pool.replace(previous, ''))
        parts.append(letter + str(count))
        previous = letter
    return (''.join(parts) + '\n').encode()


def dataset(name):
    base = Path(__file__).resolve().parents[1] / '.work' / name
    for i, kind in enumerate(KINDS):
        folder = base / kind
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / 'case.in'
        path.write_bytes(make(SEEDS[name], i, name == 'variant'))
        yield kind, path


if __name__ == '__main__':
    from plain import decode
    for name, path in dataset('train'):
        data = path.read_bytes()
        print(name, len(data), len(decode(data)) - 1)
