def prime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** 0.5) + 1))

def pern(n):
    return prime(bin(n).count("1"))

out, n = [], 0
while len(out) < 25:
    n += 1
    if pern(n):
        out.append(n)
print(" ".join(map(str, out)))
print(" ".join(str(n) for n in range(888888877, 888888889) if pern(n)))
