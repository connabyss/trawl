import math
import sys

if hasattr(sys, "set_int_max_str_digits"):  # Python 3.10.7+ limits int-to-text size; older ones have no limit
    sys.set_int_max_str_digits(0)

def stats(n):
    a, l, h, i = n, 0, n, 0
    while a != 1:
        a = math.isqrt(a if a % 2 == 0 else a ** 3)
        l += 1
        if a > h:
            h, i = a, l
    return l, h, i

print("n l h i")
for n in range(20, 40):
    l, h, i = stats(n)
    print(n, l, h, i)
print()
print("n l digits-of-h i")
for n in (113, 173, 193, 2183, 11229):
    l, h, i = stats(n)
    print(n, l, len(str(h)), i)
