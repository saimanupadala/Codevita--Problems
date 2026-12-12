import sys

MOD = 998244353

def main():
    data = sys.stdin.read().split()
    pos = 0
    def nxt():
        nonlocal pos
        v = int(data[pos]); pos += 1
        return v

    N, T, P0, BPS, SETT = nxt(), nxt(), nxt(), nxt(), nxt()
    cash = [0] * (T + 1)
    for i in range(1, T + 1):
        cash[i] = nxt()
    shares = [0] * (T + 1)
    pending = []            # (settle_tick, trader, amount)
    orders = {}             # id -> [trader, side, price, qty, seq]
    last = P0
    turnover = 0
    tick = 0
    seq = 0
    id_counter = 0
    saves = []

    def match(trader, side, price, qty):
        nonlocal last, turnover
        while qty > 0:
            best = None
            bkey = None
            for oid, o in orders.items():
                if o[1] == side:
                    continue
                key = (o[2], o[4]) if side == 0 else (-o[2], o[4])
                if bkey is None or key < bkey:
                    bkey = key
                    best = oid
            if best is None:
                break
            o = orders[best]
            if price is not None:
                if side == 0 and o[2] > price:
                    break
                if side == 1 and o[2] < price:
                    break
            if o[0] == trader:          # no self-trade: cancel the waiting order
                del orders[best]
                continue
            q = min(qty, o[3])
            p = o[2]
            value = p * q
            fee = value * BPS // 10000
            if side == 0:
                buyer, seller = trader, o[0]
            else:
                buyer, seller = o[0], trader
            st = tick + 1 + SETT
            pending.append((st, buyer, -value))
            pending.append((st, seller, value - fee))
            turnover += value - fee
            shares[buyer] += q
            shares[seller] -= q
            last = p
            o[3] -= q
            qty -= q
            if o[3] == 0:
                del orders[best]
        return qty

    def place_limit(oid, trader, side, price, qty):
        nonlocal seq
        left = match(trader, side, price, qty)
        if left > 0:
            seq += 1
            orders[oid] = [trader, side, price, left, seq]

    for _ in range(N):
        c = nxt()
        if c == 1:                                   # Limit order
            trader, side, price, qty = nxt(), nxt(), nxt(), nxt()
            id_counter += 1
            place_limit(id_counter, trader, side, price, qty)
        elif c == 2:                                 # Market order
            trader, side, qty = nxt(), nxt(), nxt()
            match(trader, side, None, qty)
        elif c == 3:                                 # Cancel
            oid = nxt()
            orders.pop(oid, None)
        elif c == 4:                                 # Change
            oid, price, qty = nxt(), nxt(), nxt()
            o = orders.get(oid)
            if o is not None:
                if price == o[2] and qty <= o[3]:
                    o[3] = qty                       # keeps its place in line
                else:
                    trader, side = o[0], o[1]
                    del orders[oid]
                    place_limit(oid, trader, side, price, qty)
        elif c == 5:                                 # Save
            saves.append((cash[:], pending[:], shares[:],
                          {k: v[:] for k, v in orders.items()},
                          last, turnover, tick))
        elif c == 6:                                 # Rollback
            if saves:
                cash, pending, shares, orders, last, turnover, tick = saves.pop()
        elif c == 7:                                 # Tick
            tick += 1
            rest = []
            for e in pending:
                if e[0] <= tick:
                    cash[e[1]] += e[2]
                else:
                    rest.append(e)
            pending = rest

    digest = 0
    for t in range(1, T + 1):
        wealth = (cash[t] + shares[t] * last) % MOD
        digest = (digest + t * wealth) % MOD
    sys.stdout.write("%d %d" % (turnover, digest))

main()
