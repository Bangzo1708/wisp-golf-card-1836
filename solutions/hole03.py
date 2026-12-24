import sys
from collections import Counter
# Letter count, most frequent first.
text = sys.stdin.read().lower()
for ch, n in Counter(c for c in text if c.isalpha()).most_common():
    print(ch, n)
