def seq(n):
    out = [n]
    while n != 1:
        n = 3 * n + 1 if n % 2 else n // 2
        out.append(n)
    return out

s = seq(27)
print(f"27 has {len(s)} numbers:")
print(" ".join(map(str, s)))
best = max(range(1, 100000), key=lambda n: (len(seq(n)), -n))
print(f"longest below 100,000: {best} with {len(seq(best))} numbers")
