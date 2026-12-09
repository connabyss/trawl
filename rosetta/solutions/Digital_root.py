def digsum(n, b):
    t = 0
    while n:
        t += n % b
        n //= b
    return t

def root(n, b):
    p, x = 0, n
    while x >= b:
        x = digsum(x, b)
        p += 1
    print(f"{n} persistence {p} root {x}")

for n in (627615, 39390, 588225, 393900588225):
    root(n, 10)
root(0x7E0, 16)
root(0x1234567, 16)
