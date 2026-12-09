def harshad(n):
    return n % sum(map(int, str(n))) == 0

out, n = [], 0
while len(out) < 20:
    n += 1
    if harshad(n):
        out.append(n)
m = 1001
while not harshad(m):
    m += 1
print(" ".join(map(str, out)), "...", m)
