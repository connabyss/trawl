def digsum(n, b):
    t = 0
    while n:
        t += n % b
        n //= b
    return t

print(digsum(1, 10), digsum(1234, 10), digsum(0xFE, 16), digsum(0xF0E, 16))
