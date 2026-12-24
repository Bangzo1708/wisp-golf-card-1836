import sys
# Prime factors of each integer on stdin.
for t in sys.stdin.read().split():
    n, d, f = int(t), 2, []
    while d * d <= n:
        while n % d == 0:
            f.append(d); n //= d
        d += 1
    if n > 1:
        f.append(n)
    print(t, "=", " x ".join(map(str, f)) or "1")
