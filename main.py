import os

TRANS = bytes.maketrans(b'#\n.SE', b'00111')


def main():
    in_dir = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    data = open(in_dir + '/' + name, 'rb').read()
    out = []

    for block in data.split(b'\n\n'):
        if not block:
            continue
        if block[-1:] != b'\n':
            block += b'\n'
        W = block.find(b'\n') + 1  # stride: row chars + newline (acts as a wall)
        C = W - 1
        R = len(block) // W
        s = block.find(b'S')
        e = block.find(b'E')
        if b'#' not in block:
            # No walls: shortest path is the Manhattan distance.
            out.append(str(abs(s // W - e // W) + abs(s % W - e % W)))
            continue
        # S or E shut in by walls/edges: no path.
        shut = False
        for p in (s, e):
            r, c = divmod(p, W)
            if not ((c > 0 and block[p - 1] != 35) or (c < C - 1 and block[p + 1] != 35)
                    or (r > 0 and block[p - W] != 35) or (r < R - 1 and block[p + W] != 35)):
                shut = True
                break
        if shut:
            out.append('-1')
            continue
        # Bitset BFS: one bit per cell (cell i -> bit N-1-i), expanding the
        # whole frontier with a few big-int ops per level. Fast when the
        # frontier is wide; when it stays narrow for many levels (long
        # corridors, perfect mazes) switch to a plain cell BFS continuing
        # from the same frontier.
        N = len(block)
        remaining = int(block.translate(TRANS), 2)
        front = 1 << (N - 1 - s)
        target = 1 << (N - 1 - e)
        remaining ^= front
        level = 0
        answer = -1
        narrow = 0
        while front:
            front = ((front << 1) | (front >> 1) | (front << W) | (front >> W)) & remaining
            level += 1
            if front & target:
                answer = level
                break
            remaining ^= front
            if level & 31 == 0 and front:
                pc = front.bit_count()
                if (level >= 96 and pc <= 10) or (level >= 512 and pc <= 20):
                    narrow += 1
                    if narrow >= 2:
                        break
                else:
                    narrow = 0
        if answer < 0 and front:
            # Narrow frontier: continue with cell BFS from this frontier.
            # Cells visited by the bitset phase stay '.' and may be
            # re-entered; that only adds walks longer than the true
            # shortest path, and each cell is enqueued at most once here.
            g = bytearray(b'#' * W)
            g += block
            g += b'#' * W
            cells = []
            while front:
                pos = front.bit_length() - 1
                idx = N - pos - 1 + W
                g[idx] = 1
                cells.append(idx)
                front ^= 1 << pos
            while cells:
                level += 1
                nxt = []
                ap = nxt.append
                for i in cells:
                    j = i - 1
                    v = g[j]
                    if v == 46:
                        g[j] = 1
                        ap(j)
                    elif v == 69:
                        answer = level
                        cells = []
                        break
                    j = i + 1
                    v = g[j]
                    if v == 46:
                        g[j] = 1
                        ap(j)
                    elif v == 69:
                        answer = level
                        cells = []
                        break
                    j = i - W
                    v = g[j]
                    if v == 46:
                        g[j] = 1
                        ap(j)
                    elif v == 69:
                        answer = level
                        cells = []
                        break
                    j = i + W
                    v = g[j]
                    if v == 46:
                        g[j] = 1
                        ap(j)
                    elif v == 69:
                        answer = level
                        cells = []
                        break
                else:
                    cells = nxt
        out.append(str(answer))

    os.makedirs(out_dir, exist_ok=True)
    open(out_dir + '/' + name[:-2] + 'out', 'w').write('\n'.join(out) + '\n')


main()
