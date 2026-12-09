seq, seen, covered = [0], {0}, {0}
first = done = None
n = 0
while done is None:
    n += 1
    a = seq[-1] - n
    if a <= 0 or a in seen:
        a = seq[-1] + n
    if a in seen and first is None:
        first = (a, n)
    seen.add(a)
    if a <= 1000:
        covered.add(a)
    seq.append(a)
    if len(covered) == 1001 and first is not None:
        done = n
print("first 15:", " ".join(map(str, seq[:15])))
print(f"first repeat: {first[0]} at n = {first[1]}")
print("all of 0 to 1000 have appeared by n =", done)
