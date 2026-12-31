# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Instances, the exercises' conditions, the maps of Ex4, answers.txt and MANIFEST.json."""
from __future__ import annotations

import hashlib
import heapq
import json
import math
import random
import re
import statistics
from pathlib import Path

import mha

KIT_VERSION = "1.0"
HERE = Path(__file__).resolve().parent
INF = math.inf

# ------------------------------------------------------------------ the exercises
INSTANCES = ("Ex1", "Ex2", "Ex3")
MAX_STATES = {"Ex1": 6, "Ex3": 8}
EX2_DEAD_END = ("t1", "t2", "t3", "t4", "t5")
EX2_GRAPH = {                                   # the graph of Ex2, as given in instances/Ex2.json
    "states": ["S", "M", "P", "G", *EX2_DEAD_END], "start": "S", "goal": "G", "w1": 2, "w2": 2,
    "edges": [["S", "M", 4], ["M", "P", 4], ["P", "G", 4], ["S", "t1", 1], ["t1", "t2", 1], ["t2", "t3", 1],
              ["t3", "t4", 1], ["t4", "t5", 1]],
    "h0": {"S": 12, "M": 8, "P": 4, "G": 0, "t1": 13, "t2": 14, "t3": 15, "t4": 16, "t5": 17},
    "h1": {"S": 0, "G": 0} | dict.fromkeys(EX2_DEAD_END, 8),         # h1 and h2 at M and P are yours
    "h2": {"S": 0, "G": 0} | dict.fromkeys(EX2_DEAD_END, 8),
}
MAX_COST, MAX_H = 20, 100
EX2_FACTOR, EX3_FACTOR = 2, 1.5
CONDITIONS = {
    "Ex1": "in SMHA*, g(s_goal) at termination is larger than the cost of the returned path",
    "Ex2": f"IMHA* with h_1 and h_2, SMHA* with h_1 alone, and SMHA* with h_2 alone each expand at least "
           f"{EX2_FACTOR} times as many states as SMHA* with h_1 and h_2",
    "Ex3": f"the path of SMHA* costs at least {EX3_FACTOR} times the path of IMHA*",
}


class InstanceError(ValueError):
    pass


def _int(x, what, lo, hi):
    if isinstance(x, bool) or not isinstance(x, int) or not lo <= x <= hi:
        raise InstanceError(f"{what} is {x!r}: it must be an integer from {lo} to {hi}")
    return x


def parse_instance(raw) -> dict:
    """Check an instance (a dict read from JSON) and return it with its keys starting with _ removed."""
    if not isinstance(raw, dict):
        raise InstanceError("an instance is a JSON object")
    raw = {k: v for k, v in raw.items() if not str(k).startswith("_")}
    for k in ("states", "edges", "start", "goal", "w1", "w2", "h0", "h1", "h2"):
        if k not in raw:
            raise InstanceError(f"the key {k!r} is missing")
    extra = set(raw) - {"states", "edges", "start", "goal", "w1", "w2", "h0", "h1", "h2", "layout"}
    if extra:
        raise InstanceError(f"unknown keys: {', '.join(sorted(extra))}")
    S = raw["states"]
    if not isinstance(S, list) or not all(isinstance(s, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9]?", s) for s in S):
        raise InstanceError('"states" is a list of names of one or two letters or digits, e.g. ["A", "B"]')
    if len(set(S)) != len(S) or not 2 <= len(S) <= 26:
        raise InstanceError('"states" must hold 2 to 26 different names')
    for k in ("start", "goal"):
        if raw[k] not in S:
            raise InstanceError(f'"{k}" is {raw[k]!r}, which is not a state')
    if raw["start"] == raw["goal"]:
        raise InstanceError("start and goal are the same state")
    seen = set()
    if not isinstance(raw["edges"], list):
        raise InstanceError('"edges" is a list of [state, state, cost]')
    for e in raw["edges"]:
        if not isinstance(e, list) or len(e) != 3 or e[0] not in S or e[1] not in S or e[0] == e[1]:
            raise InstanceError(f"edge {e!r}: write [state, state, cost] with two different states")
        _int(e[2], f"the cost of edge {e[0]}-{e[1]}", 1, MAX_COST)
        if frozenset(e[:2]) in seen:
            raise InstanceError(f"edge {e[0]}-{e[1]} appears twice")
        seen.add(frozenset(e[:2]))
    for k in ("w1", "w2"):
        _int(raw[k], k, 1, 5)
    for k in ("h0", "h1", "h2"):
        if not isinstance(raw[k], dict) or set(raw[k]) != set(S):
            raise InstanceError(f"{k} must give one value for every state")
        for s in S:
            _int(raw[k][s], f"{k}({s})", 0, MAX_H)
        if raw[k][raw["goal"]] != 0:
            raise InstanceError(f"{k}({raw['goal']}) must be 0, since {raw['goal']} is the goal")
    for u, v, c in raw["edges"]:
        if abs(raw["h0"][u] - raw["h0"][v]) > c:
            raise InstanceError(f"h0 is not consistent: |h0({u}) - h0({v})| = {abs(raw['h0'][u] - raw['h0'][v])} "
                                f"is larger than c({u},{v}) = {c}")
    gs = dijkstra(graph_of(raw), S.index(raw["start"]))
    if gs[S.index(raw["goal"])] == INF:
        raise InstanceError("there is no path from start to goal")
    return raw


def load_instance(path) -> dict:
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise InstanceError(f"not valid JSON: {exc}")
    return parse_instance(raw)


def graph_of(inst):
    ix = {s: k for k, s in enumerate(inst["states"])}
    graph = [[] for _ in ix]
    for u, v, c in inst["edges"]:
        graph[ix[u]].append((ix[v], c))
        graph[ix[v]].append((ix[u], c))
    for a in graph:                                 # successors in alphabetical order, as in the app
        a.sort(key=lambda tc: inst["states"][tc[0]])
    return graph


def dijkstra(graph, src):
    d = [INF] * len(graph)
    d[src] = 0
    pq = [(0, src)]
    while pq:
        a, u = heapq.heappop(pq)
        if a > d[u]:
            continue
        for v, c in graph[u]:
            if a + c < d[v]:
                d[v] = a + c
                heapq.heappush(pq, (d[v], v))
    return d


def tie_orders(states, k=8):
    """k rankings of the states: alphabetical (the app's), its reverse, and fixed shuffles."""
    names = sorted(states)
    out = [names, names[::-1]]
    rng = random.Random(236767)
    while len(out) < k:
        p = names[:]
        rng.shuffle(p)
        out.append(p)
    return [[p.index(s) for s in states] for p in out]


def run_instance(inst, algorithm, heuristics=("h1", "h2"), order=None):
    S = inst["states"]
    H = [[inst[h][s] for s in S] for h in ("h0", *heuristics)]
    order = order or tie_orders(S, 2)[0]
    return mha.run(graph_of(inst), S.index(inst["start"]), S.index(inst["goal"]), H, inst["w1"], inst["w2"],
                   algorithm, order)


def _measure(name, inst, hs, order):
    """(holds, value or None, text) of the exercise's condition for one tie order and heuristic order."""
    sm = run_instance(inst, "SMHA*", hs, order)
    if name == "Ex1":
        return sm.g_goal > sm.cost, sm.g_goal / sm.cost, f"g(s_goal) = {sm.g_goal}, path cost {sm.cost}"
    if name == "Ex2":
        im = run_instance(inst, "IMHA*", hs, order)
        a, b = (run_instance(inst, "SMHA*", (h,), order).n_expansions for h in ("h1", "h2"))
        r = min(im.n_expansions, a, b) / sm.n_expansions
        return (r >= EX2_FACTOR, r, f"expansions: SMHA* {sm.n_expansions}; IMHA* {im.n_expansions}; "
                                    f"SMHA* with h_1 alone {a}, with h_2 alone {b}")
    if name == "Ex3":
        im = run_instance(inst, "IMHA*", hs, order)
        return (sm.cost >= EX3_FACTOR * im.cost, sm.cost / im.cost, f"path cost: SMHA* {sm.cost}, IMHA* {im.cost}")
    raise KeyError(name)


def ex2_changes(inst) -> list:
    """What differs from the given graph of Ex2, other than the layout, and h1 and h2 at M and P."""
    G = EX2_GRAPH
    edges = lambda I: sorted((*sorted(e[:2]), e[2]) for e in I["edges"])
    if set(inst["states"]) != set(G["states"]) or edges(inst) != edges(G) or (inst["start"], inst["goal"]) != ("S", "G"):
        return ["the graph is not the given one: in Ex2 you may not change states, edges, start or goal"]
    out = [f"{k} = {inst[k]}, but in Ex2 the weights are w1 = w2 = 2" for k in ("w1", "w2") if inst[k] != G[k]]
    return out + [f"{h}({s}) = {inst[h][s]}, but the given value is {v}: in Ex2 you may change h1 and h2 at M and P only"
            for h in ("h0", "h1", "h2") for s, v in G[h].items() if inst[h][s] != v]


def check_instance(name, inst, weights=None) -> dict:
    """The exercise's condition over all tie orders and both orders of h_1 and h_2.

    {"problems": [...], "holds": bool, "worst": number, "app": text, "fails": text or None}
    """
    problems = []
    if name == "Ex2":
        problems += ex2_changes(inst)
    elif len(inst["states"]) > MAX_STATES[name]:
        problems.append(f"{len(inst['states'])} states; at most {MAX_STATES[name]} are allowed")
    if name == "Ex3" and weights and (inst["w1"], inst["w2"]) != tuple(weights):
        problems.append(f"w1 = {inst['w1']}, w2 = {inst['w2']}; your pair's weights are w1 = {weights[0]}, w2 = {weights[1]}")
    worst, fails, app, nfail, runs = INF, None, None, 0, 0
    names = sorted(inst["states"])
    for hs in (("h1", "h2"), ("h2", "h1")):
        for k, order in enumerate(tie_orders(inst["states"])):
            ok, val, text = _measure(name, inst, hs, order)
            runs += 1
            app = app or text
            worst = min(worst, val)
            if not ok:
                nfail += 1
                if fails is None:
                    ranked = [s for _, s in sorted(zip(order, inst["states"]))]
                    fails = (("h_1 and h_2 as given" if hs[0] == "h1" else "h_1 and h_2 swapped") + ", ties broken "
                             + ("alphabetically" if ranked == names else "in the order " + " ".join(ranked)) + f": {text}")
    return {"problems": problems, "holds": nfail == 0, "worst": round(worst, 4), "app": app, "fails": fails,
            "n_fail": nfail, "n_runs": runs}


def digest(inst) -> str:
    keep = {k: v for k, v in inst.items() if k != "layout"}          # the drawing does not matter
    return hashlib.sha256(json.dumps(keep, sort_keys=True).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ Ex4: maps with traps
TRAPS, MAPS, W4 = 4, 10, (2, 2)
WIDTH, HEIGHT = 52, 15


def make_map(seed):
    """A 4-connected grid with TRAPS U-shaped walls, open to the left, between start and goal.

    Returns (graph, start, goal, H, cells, wall). H[0] is the Manhattan distance; H[i] is the exact distance
    to the goal on the map that holds trap i alone, so heuristic i knows how to get around trap i only.
    """
    rng = random.Random(f"HW3-map-{seed}")
    traps = []
    for i in range(TRAPS):
        x, lo, hi, depth = 11 + 12 * i + rng.randint(-1, 1), rng.randint(1, 3), rng.randint(11, 13), rng.randint(5, 8)
        traps.append({(x, y) for y in range(lo, hi + 1)} | {(x - j, y) for j in range(depth) for y in (lo, hi)})
    start, goal = (0, HEIGHT // 2), (WIDTH - 1, HEIGHT // 2)

    def grid(wall):
        cells = [(x, y) for x in range(WIDTH) for y in range(HEIGHT) if (x, y) not in wall]
        ix = {c: k for k, c in enumerate(cells)}
        graph = [[(ix[q], 1) for q in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)) if q in ix] for x, y in cells]
        return cells, ix, graph

    wall = set().union(*traps)
    cells, ix, graph = grid(wall)
    H = [[abs(x - goal[0]) + abs(y - goal[1]) for x, y in cells]]
    for t in traps:
        _, jx, gr = grid(t)
        d = dijkstra(gr, jx[goal])
        H.append([d[jx[c]] for c in cells])
    return graph, ix[start], ix[goal], H, cells, wall


def run_maps(seed) -> list:
    """One record per map (seeds seed, seed + 1, ...) and N = 1..TRAPS, using heuristics 1, ..., N."""
    out = []
    for m in range(MAPS):
        graph, s, t, H, _, _ = make_map(seed + m)
        opt = dijkstra(graph, s)[t]
        for N in range(1, TRAPS + 1):
            rec = {"map": seed + m, "N": N, "optimal": opt}
            for alg, k in (("SMHA*", "smha"), ("IMHA*", "imha")):
                r = mha.run(graph, s, t, H[:N + 1], *W4, alg)
                rec[k] = {"expansions": r.n_expansions, "queue_ops": r.queue_ops, "cost": r.cost}
            out.append(rec)
    return out


def map_summary(runs) -> dict:
    """{N: {"smha": {...medians...}, "imha": {...}}}"""
    out = {}
    for N in range(1, TRAPS + 1):
        rs = [r for r in runs if r["N"] == N]
        out[N] = {k: {q: statistics.median(r[k][q] for r in rs) for q in ("expansions", "queue_ops")}
                  | {"ratio": statistics.median(r[k]["cost"] / r["optimal"] for r in rs)} for k in ("smha", "imha")}
    return out


# ------------------------------------------------------------------ answers.txt
ANSWER_KEYS = ("AI.use", "Ex1.mechanism", "Ex2.mechanism", "Ex3.mechanism",
               "Ex4.prediction", "Ex4.rho", "Ex4.mechanism", "Ex4.question")
NUMBER_KEYS = ("Ex4.rho",)
MAX_ANSWER = 1000


def parse_answers(text):
    """({key: text}, problems, warnings) of an answers.txt."""
    ans, problems, warnings = {}, [], []
    for no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^((?:Ex\d|AI)\.\w+)\s*:\s*(.*)$", line)
        if not m or m[1] not in ANSWER_KEYS:
            problems.append(f"answers.txt, line {no}: not of the form KEY: text with a known key (an answer must stay "
                            f"on one line): {line[:50]!r}")
            continue
        if m[1] in ans:
            problems.append(f"answers.txt: {m[1]} appears twice")
        ans[m[1]] = "" if m[2].strip() in ("", "-") else m[2].strip()
        if len(m[2]) > MAX_ANSWER:
            problems.append(f"answers.txt: {m[1]} has {len(m[2])} characters; at most {MAX_ANSWER}")
    for k in ANSWER_KEYS:
        if k not in ans:
            problems.append(f"answers.txt: the key {k} is missing (write - to skip it)")
        elif not ans[k] and k == "AI.use":
            problems.append("answers.txt: AI.use is blank: declare the AI tools you used, or write none")
        elif not ans[k]:
            warnings.append(f"{k} is blank and earns 0")
        elif k in NUMBER_KEYS:
            try:
                float(ans[k])
            except ValueError:
                warnings.append(f"{k} is {ans[k]!r}, not a number: write the number alone")
    if not ans.get("Ex4.prediction") and (ans.get("Ex4.mechanism") or ans.get("Ex4.question")):
        warnings.append("Ex4.prediction is blank, so both written answers of Ex4 earn 0")
    return ans, problems, warnings


# ------------------------------------------------------------------ MANIFEST.json
def sha(data: bytes) -> str:
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def manifest_diffs(root: Path = HERE):
    mf = HERE / "MANIFEST.json"
    if not mf.is_file():
        return None, None
    files = json.loads(mf.read_text(encoding="utf-8"))["files"]
    missing = [r for r in files if not (root / r).is_file()]
    return [r for r, h in files.items() if r not in missing and sha((root / r).read_bytes()) != h], missing


def kit_warning():
    diff, missing = manifest_diffs()
    if diff is None:
        return "WARNING: MANIFEST.json is missing, so the kit cannot check its DO-NOT-EDIT files"
    msg = []
    if diff:
        msg.append("WARNING: these DO-NOT-EDIT files differ from the original kit (the grader uses the originals): "
                   + ", ".join(diff))
    if missing:
        msg.append("WARNING: these kit files are missing: " + ", ".join(missing))
    return "\n".join(msg)
