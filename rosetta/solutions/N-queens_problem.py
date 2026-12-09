n, sunk, cols = 8, 0, []

def dfs():
    global sunk
    if len(cols) == n:
        return True
    c = len(cols)
    for r in range(n):
        if all(r != pr and abs(r - pr) != c - pc for pc, pr in enumerate(cols)):
            cols.append(r)
            if dfs():
                return True
            cols.pop()
        else:
            sunk += 1
    return False

dfs()
for r in range(n):
    print(" ".join("Q" if cols[c] == r else "." for c in range(n)))
print()
print(f"({sunk} worlds sank along the way)")
