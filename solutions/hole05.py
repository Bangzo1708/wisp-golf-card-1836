import sys
# Roman sum: add the roman numerals on stdin.
V = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)
def roman(w):
    return sum(-V[c] if i + 1 < len(w) and V[w[i + 1]] > V[c] else V[c]
               for i, c in enumerate(w))
print(sum(roman(w) for w in sys.stdin.read().upper().split()))
