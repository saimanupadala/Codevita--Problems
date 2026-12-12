import sys

def main():
    tok = sys.stdin.read().split()
    p = 0
    R, C = int(tok[0]), int(tok[1]); p = 2
    grid = []
    for i in range(R):
        grid.append(tok[p:p + C]); p += C
    L, S = int(tok[p]), int(tok[p + 1]); p += 2

    # robots found in the grid (first character is an uppercase letter)
    k = sum(1 for row in grid for x in row if x[0].isupper())
    names = tok[p:p + k]; p += k
    rest = tok[p:]
    dirs_words = {"north": 0, "east": 1, "south": 2, "west": 3}
    # find where the "name direction" pairs start
    q = 0
    while q < len(rest) and not (rest[q] in names and q + 1 < len(rest) and rest[q + 1] in dirs_words):
        q += 1
    seq_tokens = rest[:q]
    seqs = {}
    for i, nm in enumerate(names):
        seqs[nm] = seq_tokens[i] if i < len(seq_tokens) else ""
    init_dir = {}
    r2 = rest[q:]
    for i in range(0, len(r2) - 1, 2):
        init_dir[r2[i]] = dirs_words[r2[i + 1]]

    DR = [-1, 0, 1, 0]          # N E S W
    DC = [0, 1, 0, -1]
    REF = {'\\': [3, 2, 1, 0], '/': [1, 0, 3, 2]}   # beam direction after a mirror

    cell = [[None] * C for _ in range(R)]
    robots = {}
    for i in range(R):
        for j in range(C):
            x = grid[i][j]
            if x == '.':
                continue
            if x == '#' or x == '/' or x == '\\':
                cell[i][j] = x
            elif x[0] == 'c' and x[1:].isdigit():
                cell[i][j] = 'C'
            elif x[0].isupper():
                robots[x] = dict(r=i, c=j, d=init_dir[x], st=0, rng=L, cd=0,
                                 alive=True, saved=None)
    collected = set()
    turns = max((len(s) for s in seqs.values()), default=0)

    def blocked(r, c):
        return r < 0 or r >= R or c < 0 or c >= C or cell[r][c] in ('#', '/', '\\')

    for t in range(turns):
        # 1. simultaneous movement
        for nm, rb in robots.items():
            if not rb['alive']:
                continue
            s = seqs[nm]
            if t >= len(s):
                continue
            ch = s[t]
            if ch == 'L':
                rb['d'] = (rb['d'] + 3) % 4
            elif ch == 'R':
                rb['d'] = (rb['d'] + 1) % 4
            nr, nc = rb['r'] + DR[rb['d']], rb['c'] + DC[rb['d']]
            if not blocked(nr, nc):
                rb['r'], rb['c'] = nr, nc

        # 2. checkpoints
        bycell = {}
        for nm, rb in robots.items():
            if rb['alive']:
                bycell.setdefault((rb['r'], rb['c']), []).append(nm)
        for (r, c), lst in bycell.items():
            if cell[r][c] == 'C' and (r, c) not in collected:
                collected.add((r, c))
                for nm in lst:
                    rb = robots[nm]
                    rb['st'] += 10
                    rb['rng'] += 1
                    rb['saved'] = (rb['r'], rb['c'], rb['d'], rb['st'])

        # 3. lasers
        hits = {nm: set() for nm in robots}
        for nm, rb in robots.items():
            if not rb['alive'] or rb['cd'] != 0:
                continue
            r, c, d = rb['r'], rb['c'], rb['d']
            rem = rb['rng']
            steps = 0
            while steps < 2000:
                steps += 1
                r += DR[d]; c += DC[d]
                if r < 0 or r >= R or c < 0 or c >= C:
                    break
                x = cell[r][c]
                if x == '#':
                    break
                if x == '/' or x == '\\':       # mirrors cost no range
                    d = REF[x][d]
                    continue
                if rem == 0:
                    break
                rem -= 1
                here = bycell.get((r, c))
                if here:                         # any robot blocks the beam
                    for o in here:
                        if o[0] != nm[0]:        # only opposing robots are hit
                            hits[nm].add(o)
                    break
        # opposing robots sharing a cell fight each other
        for lst in bycell.values():
            for a in lst:
                for b in lst:
                    if a[0] != b[0]:
                        hits[a].add(b)

        # 4. resolve combat using strengths from before this turn's combat
        snap = {nm: rb['st'] for nm, rb in robots.items()}
        destroyed = set()
        gain = {}
        killer = set()
        for a in robots:
            for b in hits[a]:
                if a in hits[b]:                 # two-way attack
                    if a < b:
                        if snap[a] > snap[b]:
                            destroyed.add(b); gain[a] = gain.get(a, 0) + 5; killer.add(a)
                        elif snap[b] > snap[a]:
                            destroyed.add(a); gain[b] = gain.get(b, 0) + 5; killer.add(b)
                        else:
                            destroyed.add(a); destroyed.add(b)
                else:                            # one-way attack
                    destroyed.add(b); gain[a] = gain.get(a, 0) + 5; killer.add(a)
        for nm, g in gain.items():
            robots[nm]['st'] += g

        # 5. revival (or permanent elimination)
        for nm in destroyed:
            rb = robots[nm]
            if rb['saved'] is None:
                rb['alive'] = False
            else:
                rb['r'], rb['c'], rb['d'], rb['st'] = rb['saved']

        # 6. cooldowns
        for nm, rb in robots.items():
            if not rb['alive']:
                continue
            if nm in killer:
                rb['cd'] = S
            elif rb['cd'] > 0:
                rb['cd'] -= 1

    alive = [(-rb['st'], nm) for nm, rb in robots.items() if rb['alive']]
    if not alive:
        sys.stdout.write("0")
    else:
        alive.sort()
        sys.stdout.write("%s %d" % (alive[0][1], -alive[0][0]))

main()
