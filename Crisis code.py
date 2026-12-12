import sys

def main():
    lines = sys.stdin.read().split("\n")
    idx = 0
    n = len(lines)

    while idx < n and lines[idx].strip() == "":
        idx += 1
    if idx >= n:
        return

    chars = list(lines[idx].strip())
    locked = [False] * len(chars)
    idx += 1

    while idx < n and lines[idx].strip() == "":
        idx += 1
    p = int(lines[idx].strip())
    idx += 1

    patterns = []
    while len(patterns) < p and idx < n:
        s = lines[idx].strip()
        if s != "":
            patterns.append(s)
        idx += 1

    while idx < n and lines[idx].strip() == "":
        idx += 1
    q = int(lines[idx].strip())
    idx += 1

    ops = []
    while len(ops) < q and idx < n:
        s = lines[idx].strip()
        if s != "":
            ops.append(s)
        idx += 1

    history = []
    out_lines = []

    for op_line in ops:
        parts = op_line.split()
        cmd = parts[0]
        cur_len = len(chars)

        if cmd == "INSERT":
            pos = int(parts[1])
            text = parts[2]
            if 1 <= pos <= cur_len + 1:
                history.append((chars[:], locked[:]))
                ins_idx = pos - 1
                chars[ins_idx:ins_idx] = list(text)
                locked[ins_idx:ins_idx] = [False] * len(text)

        elif cmd == "DELETE":
            l = int(parts[1])
            r = int(parts[2])
            if 1 <= l <= r <= cur_len:
                has_locked = False
                for i in range(l - 1, r):
                    if locked[i]:
                        has_locked = True
                        break
                if not has_locked:
                    history.append((chars[:], locked[:]))
                    del chars[l - 1:r]
                    del locked[l - 1:r]

        elif cmd == "LOCK":
            l = int(parts[1])
            r = int(parts[2])
            if 1 <= l <= r <= cur_len:
                history.append((chars[:], locked[:]))
                for i in range(l - 1, r):
                    locked[i] = True

        elif cmd == "UNDO":
            if history:
                chars, locked = history.pop()

        elif cmd == "SCAN":
            cur_msg = "".join(chars)
            cnt = 0
            for pat in patterns:
                if pat in cur_msg:
                    cnt += 1
            out_lines.append(str(cnt))

    out_lines.append("".join(chars))
    sys.stdout.write("\n".join(out_lines))


if __name__ == "__main__":
    main()
