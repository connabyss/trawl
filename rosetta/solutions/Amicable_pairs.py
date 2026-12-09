def s(n):
    return sum(d for d in range(1, n // 2 + 1) if n % d == 0)

S = [0] + [s(n) for n in range(1, 20000)]
for n in range(2, 20000):
    m = S[n]
    if n < m < 20000 and S[m] == n:
        print(n, m)
