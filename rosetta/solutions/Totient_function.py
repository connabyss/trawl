from math import gcd

def phi(n):
    return sum(1 for k in range(1, n + 1) if gcd(n, k) == 1)

def phi_fast(n):
    r, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r

for n in range(1, 26):
    t = phi(n)
    print(f"{n} {t}" + (" prime" if t == n - 1 else ""))
for top, label in ((100, "100"), (1000, "1,000"), (10000, "10,000"), (100000, "100,000")):
    print(f"primes up to {label}:", sum(1 for n in range(2, top + 1) if phi_fast(n) == n - 1))
