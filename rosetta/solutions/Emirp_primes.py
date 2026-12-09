def prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True

def emirp(n):
    r = int(str(n)[::-1])
    return r != n and prime(n) and prime(r)

def emirps():
    n = 1
    while True:
        n += 1
        if emirp(n):
            yield n

g = emirps()
print("first 20:", " ".join(str(next(g)) for _ in range(20)))
print("between 7,700 and 8,000:", " ".join(str(n) for n in range(7700, 8000) if emirp(n)))
g = emirps()
for _ in range(9999):
    next(g)
print("10,000th:", next(g))
