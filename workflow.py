import sys
from collections import deque

DR = (-1, 0, 1, 0)
DC = (0, 1, 0, -1)


def main():
    lines = [l.rstrip('\r') for l in sys.stdin.read().split('\n')]
    idx = 0
    while idx < len(lines) and not lines[idx].strip():
        idx += 1
    if idx >= len(lines):
        return
    R, C = map(int, lines[idx].split()[:2])
    idx += 1

    g = []
    while len(g) < R and idx < len(lines):
        ln = lines[idx]
        idx += 1
        if ln == '':
            continue
        ln = ln.replace(' ', '.')
        if len(ln) < C:
            ln += '.' * (C - len(ln))
        g.append(ln)
    while len(g) < R:
        g.append('.' * C)

    # ---- find blocks: 4-connected components of '#' ----
    bid = [[-1] * C for _ in range(R)]
    cells = []   # boundary cells of each block
    words = []
    for r in range(R):
        for c in range(C):
            if g[r][c] != '#' or bid[r][c] != -1:
                continue
            n = len(cells)
            comp = []
            st = [(r, c)]
            bid[r][c] = n
            while st:
                a, b = st.pop()
                comp.append((a, b))
                for d in range(4):
                    x, y = a + DR[d], b + DC[d]
                    if 0 <= x < R and 0 <= y < C and g[x][y] == '#' and bid[x][y] == -1:
                        bid[x][y] = n
                        st.append((x, y))
            minr = min(p[0] for p in comp)
            minc = min(p[1] for p in comp)
            maxc = max(p[1] for p in comp)
            w = ''
            if minr + 1 < R:
                for ch in g[minr + 1][minc + 1:maxc]:
                    if 'A' <= ch <= 'Z':
                        w += ch
            cells.append(comp)
            words.append(w)

    if 'START' not in words or 'STOP' not in words:
        return
    s = words.index('START')
    t = words.index('STOP')
    nb = len(cells)

    # ---- BFS over blocks; wires are followed with direction state ----
    # state = (row, col, direction of travel when entering that wire cell)
    wire = '*+~'
    vis = bytearray(R * C * 4)
    dist = [-1] * nb
    par = [-1] * nb
    dist[s] = 0
    bq = deque([s])

    while bq:
        a = bq.popleft()
        st = []
        for (r, c) in cells[a]:
            for d in range(4):
                nr, nc = r + DR[d], c + DC[d]
                if 0 <= nr < R and 0 <= nc < C and g[nr][nc] in wire:
                    key = (nr * C + nc) * 4 + d
                    if not vis[key]:
                        vis[key] = 1
                        st.append(key)
        while st:
            key = st.pop()
            d = key % 4
            cell = key // 4
            r, c = divmod(cell, C)
            ch = g[r][c]
            for od in range(4):
                if od == (d + 2) % 4:        # no U-turn
                    continue
                if ch == '~' and od != d:    # crossover: go straight
                    continue
                nr, nc = r + DR[od], c + DC[od]
                if not (0 <= nr < R and 0 <= nc < C):
                    continue
                nch = g[nr][nc]
                if nch == '#':
                    b = bid[nr][nc]
                    if dist[b] == -1:
                        dist[b] = dist[a] + 1
                        par[b] = a
                        bq.append(b)
                elif nch in wire:
                    k2 = (nr * C + nc) * 4 + od
                    if not vis[k2]:
                        vis[k2] = 1
                        st.append(k2)

    if dist[t] == -1:
        return

    path = []
    x = t
    while x != -1:
        path.append(x)
        x = par[x]
    path.reverse()
    sys.stdout.write(' '.join(words[i] for i in path[1:-1]))


main()
