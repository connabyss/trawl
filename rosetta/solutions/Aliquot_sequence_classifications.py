def s(n):
    if n == 1:
        return 0
    total, d = 1, 2
    while d * d <= n:
        if n % d == 0:
            total += d + (n // d if d * d != n else 0)
        d += 1
    return total

def classify(k):
    seq = [k]
    while True:
        t = s(seq[-1])
        seq.append(t)
        if t == 0:
            return seq, "terminating"
        if t in seq[:-1]:
            period = len(seq) - 1 - seq.index(t)  # t shows up once before: this is its first repeat
            if t == k:
                return seq, {1: "perfect", 2: "amicable"}.get(period, "sociable")
            return seq, "aspiring" if period == 1 else "cyclic"
        if len(seq) == 16 or t > 2 ** 47:
            return seq, "non-terminating"

for k in list(range(1, 11)) + [11, 12, 28, 496, 220, 1184, 12496, 1264460, 790, 909, 562, 1064, 1488]:
    seq, kind = classify(k)
    print(f"{k} : {' '.join(map(str, seq))} {kind}")
