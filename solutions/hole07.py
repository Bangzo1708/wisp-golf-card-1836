# Game of life: run a glider for twenty generations.
live = {(1, 0), (2, 1), (0, 2), (1, 2), (2, 2)}
for gen in range(21):
    print("generation", gen, "cells", len(live))
    near = {}
    for x, y in live:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx or dy:
                    near[x + dx, y + dy] = near.get((x + dx, y + dy), 0) + 1
    live = {c for c, k in near.items() if k == 3 or (k == 2 and c in live)}
