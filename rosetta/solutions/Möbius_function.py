def mu(n):
    r, p = 1, 2
    while p * p <= n:
        if n % p == 0:
            n //= p
            if n % p == 0:
                return 0
            r = -r
        p += 1
    return -r if n > 1 else r

line = ".  "
for n in range(1, 100):
    v = mu(n)
    line += (" " if v >= 0 else "") + f"{v} "
    if n % 10 == 9:
        print(line.rstrip())
        line = ""
