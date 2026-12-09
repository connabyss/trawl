N = 10_000_000
sieve = bytearray([1]) * N
sieve[0:2] = b"\0\0"
for p in range(2, int(N ** 0.5) + 1):
    if sieve[p]:
        sieve[p * p::p] = bytearray(len(range(p * p, N, p)))

def pairs(limit):
    return sum(1 for p in range(2, limit - 2) if sieve[p] and sieve[p + 2])

print("under 100:", pairs(100))
print("under 1,000:", pairs(1000))
print("under 100,000:", pairs(100000))
print("under 10,000,000:", pairs(N))
