# Number spiral: clockwise spiral in a 7x7 grid.
n, x, y, dx, dy = 7, 0, 0, 1, 0
g = [[0] * n for _ in range(n)]
for v in range(1, n * n + 1):
    g[y][x] = v
    if not (0 <= x + dx < n and 0 <= y + dy < n and not g[y + dy][x + dx]):
        dx, dy = -dy, dx
    x, y = x + dx, y + dy
for row in g:
    print(" ".join(f"{v:3}" for v in row))
