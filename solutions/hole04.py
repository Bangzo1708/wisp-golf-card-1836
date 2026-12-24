from itertools import groupby
# Look and say: first ten terms from seed 1.
term = "1"
for _ in range(10):
    print(term)
    term = "".join(str(len(list(g))) + d for d, g in groupby(term))
