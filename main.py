import os

# Stickers are (position, normal) with coordinates in {-1, 1}; axes are
# x=right, y=up, z=front. Move permutations are derived geometrically.
STICKERS = []
for x in (-1, 1):
    for y in (-1, 1):
        for z in (-1, 1):
            for normal in ((x, 0, 0), (0, y, 0), (0, 0, z)):
                STICKERS.append(((x, y, z), normal))
INDEX = {s: i for i, s in enumerate(STICKERS)}
SOLVED = bytes(
    {(1, 0, 0): 0, (-1, 0, 0): 1, (0, 1, 0): 2,
     (0, -1, 0): 3, (0, 0, 1): 4, (0, 0, -1): 5}[normal]
    for _, normal in STICKERS)


def quarter(face):
    def rot(v):
        x, y, z = v
        if face == "U":
            return (-z, y, x)
        if face == "R":
            return (x, z, -y)
        return (y, -x, z)  # F

    layer = {"U": (1, 1), "R": (0, 1), "F": (2, 1)}[face]
    perm = list(range(24))
    for i, (pos, normal) in enumerate(STICKERS):
        if pos[layer[0]] == layer[1]:
            perm[INDEX[(rot(pos), rot(normal))]] = i
    return tuple(perm)


def compose(p, q):
    # Apply p first, then q: new_state[i] = state[p[q[i]]]... state after
    # p is s1[i] = s[p[i]]; after q, s2[i] = s1[q[i]] = s[p[q[i]]].
    return tuple(p[q[i]] for i in range(24))


MOVES = {}
for face in "URF":
    q = quarter(face)
    MOVES[face] = q
    MOVES[face + "2"] = compose(q, q)
    MOVES[face + "'"] = compose(compose(q, q), q)
PERMS = [(move[0], perm) for move, perm in MOVES.items()]


def apply(state, perm):
    return bytes(map(state.__getitem__, perm))


def build_table(depth=4):
    table = {SOLVED: 0}
    frontier = [(SOLVED, "")]
    seen = {(SOLVED, "")}
    for d in range(1, depth + 1):
        nxt = []
        for state, last in frontier:
            for face, perm in PERMS:
                if face == last:
                    continue
                ns = apply(state, perm)
                if ns not in table:
                    table[ns] = d
                if (ns, face) not in seen:
                    seen.add((ns, face))
                    nxt.append((ns, face))
        frontier = nxt
    return table


TABLE = build_table()


def distance(state):
    if state in TABLE:
        return TABLE[state]
    best = 7
    frontier = [(state, "")]
    seen = {(state, "")}
    for d in range(1, 4):
        nxt = []
        for cur, last in frontier:
            for face, perm in PERMS:
                if face == last:
                    continue
                ns = apply(cur, perm)
                if (ns, face) in seen:
                    continue
                seen.add((ns, face))
                got = TABLE.get(ns)
                if got is not None and d + got < best:
                    best = d + got
                nxt.append((ns, face))
        frontier = nxt
        if best <= d + 1:
            break
    return best


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = next(n for n in sorted(os.listdir(in_dir)) if n.endswith(".in"))
    with open(os.path.join(in_dir, name)) as f:
        lines = f.read().split("\n")
    out = []
    cache = {}
    for line in lines[1:1 + int(lines[0])]:
        parts = line.split()
        state = SOLVED
        for move in parts[1:]:
            state = apply(state, MOVES[move])
        if state not in cache:
            cache[state] = distance(state)
        out.append(str(cache[state]))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
