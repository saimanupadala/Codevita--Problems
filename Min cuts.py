import sys, math
EPS = 1e-7

def cross(a, b): return a[0]*b[1]-a[1]*b[0]

def on_seg(m, p, q):
    dx, dy = q[0]-p[0], q[1]-p[1]
    L2 = dx*dx+dy*dy
    t = ((m[0]-p[0])*dx+(m[1]-p[1])*dy)/L2
    if t < -1e-9 or t > 1+1e-9: return False
    x = p[0]+t*dx-m[0]; y = p[1]+t*dy-m[1]
    return x*x+y*y < 1e-12

def cut_ts(p, q, others):
    dx, dy = q[0]-p[0], q[1]-p[1]
    L2 = dx*dx+dy*dy; L = math.sqrt(L2)
    ts = [0.0, 1.0]
    for r, s in others:
        ex, ey = s[0]-r[0], s[1]-r[1]
        den = dx*ey-dy*ex
        if abs(den) > EPS:
            t = ((r[0]-p[0])*ey-(r[1]-p[1])*ex)/den
            u = ((r[0]-p[0])*dy-(r[1]-p[1])*dx)/den
            if -EPS <= t <= 1+EPS and -EPS <= u <= 1+EPS: ts.append(t)
        else:
            cr = (r[0]-p[0])*dy-(r[1]-p[1])*dx
            if abs(cr) <= EPS*max(1.0, L):
                for w in (r, s):
                    t = ((w[0]-p[0])*dx+(w[1]-p[1])*dy)/L2
                    if 0 < t < 1: ts.append(t)
    ts.sort()
    out = [ts[0]]
    for t in ts[1:]:
        if (t-out[-1])*L > 1e-6: out.append(t)
    return out

def pieces(p, q, others):
    ts = cut_ts(p, q, others)
    dx, dy = q[0]-p[0], q[1]-p[1]
    res = []
    for i in range(len(ts)-1):
        a = (p[0]+ts[i]*dx, p[1]+ts[i]*dy)
        b = (p[0]+ts[i+1]*dx, p[1]+ts[i+1]*dy)
        if ts[i+1]-ts[i] > 1e-9: res.append((a, b))
    return res

def pip(pt, polys):
    x, y = pt
    for poly in polys:
        inside = False
        n = len(poly)
        for i in range(n):
            x1, y1 = poly[i]; x2, y2 = poly[(i+1) % n]
            if (y1 > y) != (y2 > y):
                xi = x1+(y-y1)*(x2-x1)/(y2-y1)
                if xi > x: inside = not inside
        if inside: return True
    return False

class Shape:
    def __init__(self, segs):
        segs = [((float(a), float(b)), (float(c), float(d))) for a, b, c, d in segs if (a, b) != (c, d)]
        coords = {}
        def vk(p):
            k = (round(p[0]*1e5), round(p[1]*1e5))
            coords.setdefault(k, p)
            return k
        edges = {}
        for i, (p, q) in enumerate(segs):
            others = [s for j, s in enumerate(segs) if j != i]
            for a, b in pieces(p, q, others):
                ka, kb = vk(a), vk(b)
                if ka != kb: edges[frozenset((ka, kb))] = (ka, kb)
        nbr = {}
        for ka, kb in edges.values():
            nbr.setdefault(ka, []).append(kb); nbr.setdefault(kb, []).append(ka)
        for k in nbr:
            c = coords[k]
            nbr[k].sort(key=lambda o: math.atan2(coords[o][1]-c[1], coords[o][0]-c[0]))
        seen = {}; cyc_area = []; polys = []
        for u in nbr:
            for v in nbr[u]:
                if (u, v) in seen: continue
                cid = len(cyc_area); pts = []; a, b = u, v
                while (a, b) not in seen:
                    seen[(a, b)] = cid; pts.append(coords[a])
                    lst = nbr[b]; w = lst[(lst.index(a)-1) % len(lst)]
                    a, b = b, w
                area = 0
                for i in range(len(pts)):
                    area += cross(pts[i], pts[(i+1) % len(pts)])
                area /= 2
                cyc_area.append(area)
                if area > 1e-9: polys.append(pts)
        self.edges = []; self.bound = []; self.left = []
        for ka, kb in edges.values():
            self.edges.append((coords[ka], coords[kb]))
            c1 = cyc_area[seen[(ka, kb)]]; c2 = cyc_area[seen[(kb, ka)]]
            self.bound.append(c1 <= 1e-9 or c2 <= 1e-9)
            self.left.append((c1 > 1e-9, c2 > 1e-9))
        self.polys = polys
        vs = {}
        for p, q in self.edges:
            vs[(round(p[0]*1e5), round(p[1]*1e5))] = p; vs[(round(q[0]*1e5), round(q[1]*1e5))] = q
        self.verts = list(vs.values())
    def edge_at(self, m):
        for i, (p, q) in enumerate(self.edges):
            if on_seg(m, p, q): return i
        return -1
    def inside(self, m):
        return self.edge_at(m) >= 0 or pip(m, self.polys)
    def stretches(self):
        lines = {}
        for p, q in self.edges:
            dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy)
            dx /= L; dy /= L
            if dx < -EPS or (abs(dx) <= EPS and dy < 0): dx, dy = -dx, -dy
            key = (round(dx, 5), round(dy, 5), round(p[0]*dy-p[1]*dx, 5))
            t1 = p[0]*dx+p[1]*dy; t2 = q[0]*dx+q[1]*dy
            lines.setdefault(key, []).append((min(t1, t2), max(t1, t2), (dx, dy), p))
        res = []
        for key, iv in lines.items():
            iv.sort(); cs, ce = iv[0][0], iv[0][1]
            d, p0 = iv[0][2], iv[0][3]
            base = (p0[0]-(p0[0]*d[0]+p0[1]*d[1])*d[0], p0[1]-(p0[0]*d[0]+p0[1]*d[1])*d[1])
            for s, e, _, _ in iv[1:]:
                if s <= ce+1e-6: ce = max(ce, e)
                else:
                    res.append(((base[0]+cs*d[0], base[1]+cs*d[1]), (base[0]+ce*d[0], base[1]+ce*d[1]))); cs, ce = s, e
            res.append(((base[0]+cs*d[0], base[1]+cs*d[1]), (base[0]+ce*d[0], base[1]+ce*d[1])))
        return res

def count_cuts(cps):
    lines = {}
    for p, q in cps:
        dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy)
        dx /= L; dy /= L
        if dx < -EPS or (abs(dx) <= EPS and dy < 0): dx, dy = -dx, -dy
        key = (round(dx, 4), round(dy, 4), round(p[0]*dy-p[1]*dx, 4))
        t1 = p[0]*dx+p[1]*dy; t2 = q[0]*dx+q[1]*dy
        lines.setdefault(key, []).append((min(t1, t2), max(t1, t2)))
    total = 0
    for iv in lines.values():
        iv.sort(); ce = iv[0][1]; total += 1
        for s, e in iv[1:]:
            if s <= ce+1e-6: ce = max(ce, e)
            else: total += 1; ce = e
    return total

def solve(A, B):
    SA, SB = Shape(A), Shape(B)
    best = None
    tried = set()
    fs = SA.stretches(); es = SB.stretches()
    for (ep, eq) in es:
        ed = complex(eq[0]-ep[0], eq[1]-ep[1])
        for (fp, fq) in fs:
            fd = complex(fq[0]-fp[0], fq[1]-fp[1])
            if abs(ed) > abs(fd)+1e-6: continue
            for sgn in (1, -1):
                z = (sgn*fd/abs(fd))*(ed/abs(ed)).conjugate()
                for pe in (ep, eq):
                    pec = complex(*pe)
                    for q in SA.verts:
                        if not on_seg(q, fp, fq): continue
                        t = complex(*q)-z*pec
                        key = (round(z.real, 5), round(z.imag, 5), round(t.real, 4), round(t.imag, 4))
                        if key in tried: continue
                        tried.add(key)
                        c = evaluate(SA, SB, z, t)
                        if c is not None and (best is None or c < best):
                            best = c
                            if best == 0: return 0
    return -1 if best is None else best

def evaluate(SA, SB, z, t):
    def T(p):
        w = z*complex(*p)+t
        return (w.real, w.imag)
    for v in SB.verts:
        if not SA.inside(T(v)): return None
    Bt = [(T(p), T(q)) for p, q in SB.edges]
    Aedges = SA.edges
    cps = []
    for idx, (p, q) in enumerate(Bt):
        dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy)
        nx, ny = -dy/L, dx/L
        for a, b in pieces(p, q, Aedges):
            m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            if not SA.inside(m): return None
            for side, ok in ((1, SB.left[idx][0]), (-1, SB.left[idx][1])):
                if ok and not SA.inside((m[0]+side*nx*1e-4, m[1]+side*ny*1e-4)): return None
            ia = SA.edge_at(m)
            if not SB.bound[idx]:
                if ia < 0: return None
            elif ia < 0 or not SA.bound[ia]:
                cps.append((a, b))
    Bpolys = [[T(p) for p in poly] for poly in SB.polys]
    for p, q in Aedges:
        for a, b in pieces(p, q, Bt):
            m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
            if any(on_seg(m, r, s) for r, s in Bt): continue
            if pip(m, Bpolys): return None
    return count_cuts(cps)

def main():
    d = sys.stdin.read().split(); i = 0
    n = int(d[i]); i += 1
    A = []
    for _ in range(n):
        A.append(tuple(int(x) for x in d[i:i+4])); i += 4
    m = int(d[i]); i += 1
    B = []
    for _ in range(m):
        B.append(tuple(int(x) for x in d[i:i+4])); i += 4
    sys.stdout.write(str(solve(A, B)))
main()
