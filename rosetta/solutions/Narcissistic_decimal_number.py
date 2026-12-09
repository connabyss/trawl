out, n = [], 0
while len(out) < 25:
    k = len(str(n))
    if sum(int(d) ** k for d in str(n)) == n:
        out.append(n)
    n += 1
print(" ".join(map(str, out)))
