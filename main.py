import os
import sys

# Byte translation for building the distance arrays: a wall becomes
# 0, every open cell becomes 1 ("not visited yet"). A visited cell
# stores its distance + 2 (negated for the exit search), so 1 and 0
# can never be confused with a
# real distance and one comparison per neighbour is enough.
_TO_DIST = bytes(0 if i == 35 else 1 for i in range(256))




def solve_block(block):
    rows = block.split(b"\n")
    while rows and not rows[-1]:
        rows.pop()
    if not rows:
        return None
    cols = len(rows[0])
    nrows = len(rows)
    si = block.find(b"S")
    ei = block.find(b"E")
    s_row, s_col = divmod(si, cols + 1)
    e_row, e_col = divmod(ei, cols + 1)

    if nrows == 1 or cols == 1:
        lo, hi = (si, ei) if si < ei else (ei, si)
        if b"#" in block[lo:hi]:
            return -1
        return abs(s_row - e_row) + abs(s_col - e_col)
    if b"#" not in block:
        # Open floor: nothing can beat the row/column distance.
        return abs(s_row - e_row) + abs(s_col - e_col)

    stride = cols + 2
    # Padded grid with a wall border, so neighbour steps need no
    # bounds tests and can never wrap onto another row.
    grid = bytearray(b"#" * (stride * (nrows + 2)))
    for i, row in enumerate(rows):
        start = (i + 1) * stride + 1
        grid[start:start + cols] = row
    start = (s_row + 1) * stride + s_col + 1
    goal = (e_row + 1) * stride + e_col + 1

    # Search from both ends, always growing the smaller frontier.
    # On open ground this explores a fraction of the cells a one-way
    # search would, and when one end is boxed in, that side runs out
    # of frontier quickly instead of the whole maze being walked.
    cells = list(grid.translate(_TO_DIST))
    cells[start] = 2
    cells[goal] = -2
    front_a = [start]
    front_b = [goal]
    # Both searches share one array: a cell the start search owns
    # holds distance + 2, a cell the exit search owns holds
    # -(distance + 2), 1 is open and unvisited, 0 is a wall. One
    # look-up per neighbour tells all four apart. The four neighbour
    # steps are written out longhand, once per search direction,
    # because building a tuple of neighbours for every cell and
    # testing the sign on every neighbour both showed up clearly in
    # timings on large mazes. A level is always finished before a
    # meeting is trusted: a later cell in the same level can meet
    # the other search closer to its end.
    da = db = 0
    while front_a and front_b:
        new_front = []
        append = new_front.append
        best = None
        if len(front_a) <= len(front_b):
            da += 1
            stored = da + 2
            for pos in front_a:
                nb = pos - 1
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value <= -2:
                    total = da - value - 2
                    if best is None or total < best:
                        best = total
                nb = pos + 1
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value <= -2:
                    total = da - value - 2
                    if best is None or total < best:
                        best = total
                nb = pos - stride
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value <= -2:
                    total = da - value - 2
                    if best is None or total < best:
                        best = total
                nb = pos + stride
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value <= -2:
                    total = da - value - 2
                    if best is None or total < best:
                        best = total
            front_a = new_front
        else:
            db += 1
            stored = -(db + 2)
            for pos in front_b:
                nb = pos - 1
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value >= 2:
                    total = db + value - 2
                    if best is None or total < best:
                        best = total
                nb = pos + 1
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value >= 2:
                    total = db + value - 2
                    if best is None or total < best:
                        best = total
                nb = pos - stride
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value >= 2:
                    total = db + value - 2
                    if best is None or total < best:
                        best = total
                nb = pos + stride
                value = cells[nb]
                if value == 1:
                    cells[nb] = stored
                    append(nb)
                elif value >= 2:
                    total = db + value - 2
                    if best is None or total < best:
                        best = total
            front_b = new_front
        if best is not None:
            return best
    return -1


def solve(data):
    answers = []
    for block in data.strip(b"\n").split(b"\n\n"):
        ans = solve_block(block)
        if ans is not None:
            answers.append(str(ans))
    return ("\n".join(answers) + "\n").encode()


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        with open("/output/" + out_name, "wb") as fh:
            fh.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
