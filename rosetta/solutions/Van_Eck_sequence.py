seq, last = [0], {}
for n in range(999):
    a = seq[-1]
    seq.append(n - last[a] if a in last else 0)
    last[a] = n
print("terms 1 to 10:", " ".join(map(str, seq[:10])))
print("terms 991 to 1000:", " ".join(map(str, seq[990:1000])))
