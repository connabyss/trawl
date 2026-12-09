N = 20000
s = [0] * (N + 1)
for d in range(1, N // 2 + 1):
    for m in range(2 * d, N + 1, d):
        s[m] += d
print("deficient:", sum(s[n] < n for n in range(1, N + 1)))
print("perfect:", sum(s[n] == n for n in range(1, N + 1)))
print("abundant:", sum(s[n] > n for n in range(1, N + 1)))
