from collections import deque
# The way out: shortest maze path, S to E (BFS).
M = ["S....#", ".##..#", ".#....", ".#.##.", "...#.E"]
q, seen = deque([(0, 0)]), {(0, 0): None}
while q:
    x, y = q.popleft()
    for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
        a, b = x + dx, y + dy
        if 0 <= b < 5 and 0 <= a < 6 and M[b][a] != "#" and (a,b) not in seen:
            seen[a,b] = (x,y); q.append((a,b))
path, c = [], (5,4)
while c:
    path.append(c); c = seen[c]
print(len(path) - 1, "steps", path[::-1])
