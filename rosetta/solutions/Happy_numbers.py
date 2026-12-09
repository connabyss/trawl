def happy(n):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = sum(int(d) ** 2 for d in str(n))
    return n == 1

out, n = [], 1
while len(out) < 8:
    if happy(n):
        out.append(n)
    n += 1
print(" ".join(map(str, out)))
