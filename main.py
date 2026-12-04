# Sirius Checkers: English draughts for make.fun tiny-checkers:
# alpha-beta + capture quiescence, iterative deepening, fixed budget
import json
from os import environ
from urllib.request import Request, urlopen

URL = environ["MAKEFUN_ENV_URL"]
SQ = [(2 * (i % 4) + (i // 4) % 2, i // 4) for i in range(32)]
NM = ["abcdefgh"[f] + str(r + 1) for f, r in SQ]


def ix(f, r):
    return r * 4 + (f - r % 2) // 2


STEP = [[(ix(f + df, r + dr), ix(f + 2 * df, r + 2 * dr) if -1 < f + 2 * df < 8 and -1 < r + 2 * dr < 8 else -1)
         for df in (1, -1) for dr in (1, -1) if -1 < f + df < 8 and -1 < r + dr < 8]
        for f, r in SQ]
MB = [100 + (0, 4, 7, 11, 16, 22, 30, 0)[r] + (4 if 2 <= f <= 5 else 0) + (6 if r == 0 else 0) for f, r in SQ]
INF = 10**9
MATE = 10**5
nodes = 0


def md(a, c):
    return ix((SQ[a][0] + SQ[c][0]) // 2, (SQ[a][1] + SQ[c][1]) // 2)


def jp(b, i, pc, path, out):
    for j, k in STEP[i]:
        if k < 0 or b[k] or b[j] * pc >= 0:
            continue
        if abs(pc) == 1 and (SQ[j][1] - SQ[i][1]) * pc < 0:
            continue
        nb = b[:]
        nb[i] = 0; nb[j] = 0
        crown = abs(pc) == 1 and SQ[k][1] in (0, 7)
        nb[k] = pc * 2 if crown else pc
        if crown:
            out.append(path + [k])
        else:
            n0 = len(out)
            jp(nb, k, pc, path + [k], out)
            if len(out) == n0:
                out.append(path + [k])


def mv(b, side):
    caps, quiet = [], []
    for i in range(32):
        pc = b[i]
        if pc * side <= 0:
            continue
        jp(b, i, pc, [i], caps)
        for j, k in STEP[i]:
            if not b[j] and (abs(pc) == 2 or (SQ[j][1] - SQ[i][1]) * pc > 0):
                quiet.append([i, j])
    return caps if caps else quiet


def ap(b, p):
    pc = b[p[0]]
    b[p[0]] = 0
    for a, c in zip(p, p[1:]):
        if abs(SQ[a][1] - SQ[c][1]) == 2:
            b[md(a, c)] = 0
    if abs(pc) == 1 and SQ[p[-1]][1] in (0, 7):
        pc *= 2
    b[p[-1]] = pc


def msc(b, m):
    s = 0
    for a, c in zip(m, m[1:]):
        if abs(SQ[a][1] - SQ[c][1]) == 2:
            s += 290 if abs(b[md(a, c)]) == 2 else 100
    return s


def ev(b, side):
    s, n = 0, 0
    for i, pc in enumerate(b):
        if pc:
            n += 1
            s += (MB[i] if pc == 1 else MB[31 - i] if pc == -1 else 300) * (pc // abs(pc))
    if n <= 10:
        s = s * (26 - n) // 16
    return s * side

def se(b, side, depth, alpha, beta):
    global nodes
    nodes += 1
    ms = mv(b, side)
    if not ms:
        return -MATE - max(depth, 0)
    if depth <= 0 and abs(SQ[ms[0][0]][1] - SQ[ms[0][1]][1]) != 2:
        return ev(b, side)
    ms.sort(key=lambda m: msc(b, m), reverse=True)
    best = -INF
    for m in ms:
        nb = b[:]
        ap(nb, m)
        v = -se(nb, -side, depth - 1 if depth > 0 else 0, -beta, -alpha)
        if v > best:
            best = v
        if v > alpha:
            alpha = v
        if alpha >= beta:
            break
    return best


MAP = {".":0,"b":1,"B":2,"w":-1,"W":-2}

def choose(pos, legal):
    global nodes
    b = [MAP[c] for c in pos.split()[0]]
    side = 1 if pos.split()[1] == "b" else -1
    if len(legal) == 1:
        return legal[0]
    cand = [(tuple(NM.index(s[i:i + 2]) for i in range(0, len(s), 2)), s) for s in legal]
    cand.sort(key=lambda cs: msc(b, list(cs[0])), reverse=True)
    best, nodes, depth = cand[0][1], 0, 1
    while depth <= 24 and nodes < 9000:
        a, rb = -INF, best
        for p, s in cand:
            nb = b[:]
            ap(nb, list(p))
            v = -se(nb, -side, depth - 1, -INF, -a)
            if v > a:
                a, rb = v, s
        best = rb
        depth += 1
    return best


def post(p, body):
    with urlopen(Request(URL + p, data=json.dumps(body).encode(), headers={"content-type": "application/json"})) as r:
        return json.load(r)


while True:
    g = post("/game", {})
    if g["status"] == "done":
        break
    while g["status"] == "your_move":
        g = post("/move", {"game": g["game"], "move": choose(g["position"], g["legal_moves"])})
