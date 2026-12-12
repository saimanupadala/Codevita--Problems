import sys

# Each family lists the shape seen at rotation 1,2,3,4 (0 = matches no shape in Fig-1.1),
# starting from every member of the family.
fam = {}
def cyc(lst):
    for i in range(4):
        if lst[i]:
            fam[lst[i]] = lst[i:] + lst[:i]

cyc([1, 11, 45, 32])      # thick arrows
cyc([13, 9, 44, 33])      # thick T
cyc([14, 17, 35, 47])     # line + dot
cyc([29, 37, 16, 27])     # thin T with arrow
cyc([25, 15, 38, 36])     # F shape
cyc([4, 21, 4, 21])
cyc([12, 48, 12, 48])
for a, b in ((2, 40), (3, 20), (41, 50), (43, 0)):
    fam[a] = [a, 0, b if b else a, 0]
    if b: fam[b] = [b, 0, a, 0]
fam[23] = [23, 39, 0, 0]; fam[39] = [39, 0, 0, 23]
fam[22] = [22, 30, 0, 0]; fam[30] = [30, 0, 0, 22]
fam[19] = [19, 42, 0, 0]; fam[42] = [42, 0, 0, 19]
for s in (5, 7, 18, 28, 31, 34, 49):
    fam[s] = [s] * 4
for s in (6, 8, 10, 24, 26, 46):
    fam[s] = [s, 0, 0, 0]

def main():
    d = sys.stdin.read().split()
    r, c = int(d[0]), int(d[1])
    vals = [int(x) for x in d[2:2 + r * c]]
    k = int(d[2 + r * c])
    if any(v < 1 or v > 50 for v in vals) or len(set(vals)) != len(vals):
        sys.stdout.write("-1"); return
    idx = (k - 1) % 4
    sys.stdout.write(str(sum(fam[v][idx] for v in vals)))

main()
