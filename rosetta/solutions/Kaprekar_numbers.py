def kap(n):
    if n == 1:
        return True
    sq, p = n * n, 10
    while p < sq:
        right = sq % p
        if right > 0 and sq // p + right == n:
            return True
        p *= 10
    return False

print(" ".join(str(n) for n in range(1, 10000) if kap(n)))
print("below 1,000,000:", sum(kap(n) for n in range(1, 1000000)))
