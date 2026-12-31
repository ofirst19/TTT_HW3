# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Line-by-line traces of SMHA* and IMHA* for the app (view.py). mha.py is the version to read and to run.

Variants: smha (the slides' pseudocode), one_closed (a single CLOSED list), imha (own g, bp, CLOSED per search).
Ties in OPEN are broken by the smaller key, then alphabetically.
"""
import heapq
import json
import math

INF = math.inf

PSEUDO = {
    "smha": {
        "init": [
            "g(s_start) ← 0,  g(s_goal) ← ∞",
            "bp(s_start) ← NULL,  bp(s_goal) ← NULL",
            "for i ∈ {0, …, N} do",
            "    OPEN_i ← ∅",
            "    insert s_start to OPEN_i with key(s_start, i)",
            "CLOSED_anchor ← ∅,  CLOSED_inad ← ∅",
        ],
        "main": [
            "init()",
            "while OPEN_0.min_key() < ∞ do",
            "  for i ∈ {1, …, N} do",
            "    if OPEN_i.min_key() ≤ w2 · OPEN_0.min_key() then",
            "      if g(s_goal) ≤ OPEN_i.min_key() then",
            "        if g(s_goal) < ∞ then",
            "          terminate and return path pointed by bp(s_goal)",
            "      else",
            "        s ← OPEN_i.top()",
            "        expand_state(s);   insert s to CLOSED_inad",
            "    else",
            "      if g(s_goal) ≤ OPEN_0.min_key() then",
            "        if g(s_goal) < ∞ then",
            "          terminate and return path pointed by bp(s_goal)",
            "      else",
            "        s ← OPEN_0.top()",
            "        expand_state(s);   insert s to CLOSED_anchor",
        ],
        "key": ["return g(s) + w1 · h_i(s)"],
        "expand_state": [
            "∀i remove s from OPEN_i",
            "for all s' ∈ Succ(s) do",
            "  if s' was never generated then",
            "    g(s') ← ∞,   bp(s') ← NULL",
            "  if g(s') > g(s) + c(s, s') then",
            "    g(s') ← g(s) + c(s, s'),   bp(s') ← s",
            "    if s' ∉ CLOSED_anchor then",
            "      insert / update s' in OPEN_0 with key(s', 0)",
            "      if s' ∉ CLOSED_inad then",
            "        for i = 1 … N do",
            "          if key(s', i) ≤ w2 · key(s', 0) then",
            "            insert / update s' in OPEN_i with key(s', i)",
        ],
    }
}
# one CLOSED list: same text with the four changed lines
_oc = json.loads(json.dumps(PSEUDO["smha"]))
_oc["init"][5] = "CLOSED ← ∅                                   (one list)"
_oc["main"][9] = "        expand_state(s);   insert s to CLOSED"
_oc["main"][16] = "        expand_state(s);   insert s to CLOSED"
_oc["expand_state"][6] = "    if s' ∉ CLOSED then"
_oc["expand_state"][8] = "      if s' ∉ CLOSED then"
PSEUDO["one_closed"] = _oc
CHANGED = {"one_closed": {("init", 6), ("main", 10), ("main", 17), ("expand_state", 7), ("expand_state", 9)}}

PSEUDO["imha"] = {
    "init": [
        "for i ∈ {0, …, N} do",
        "    g_i(s_start) ← 0,  g_i(s_goal) ← ∞,  bp_i(·) ← NULL",
        "    OPEN_i ← ∅",
        "    insert s_start to OPEN_i with key(s_start, i)",
        "    CLOSED_i ← ∅",
    ],
    "main": [
        "init()",
        "while OPEN_0.min_key() < ∞ do",
        "  for i ∈ {1, …, N} do",
        "    if OPEN_i.min_key() ≤ w2 · OPEN_0.min_key() then",
        "      if g_i(s_goal) ≤ OPEN_i.min_key() then",
        "        if g_i(s_goal) < ∞ then",
        "          terminate and return path pointed by bp_i(s_goal)",
        "      else",
        "        s ← OPEN_i.top()",
        "        expand_state(s, i);   insert s to CLOSED_i",
        "    else",
        "      if g_0(s_goal) ≤ OPEN_0.min_key() then",
        "        if g_0(s_goal) < ∞ then",
        "          terminate and return path pointed by bp_0(s_goal)",
        "      else",
        "        s ← OPEN_0.top()",
        "        expand_state(s, 0);   insert s to CLOSED_0",
    ],
    "key": ["return g_i(s) + w1 · h_i(s)"],
    "expand_state": [
        "remove s from OPEN_i                    (search i only)",
        "for all s' ∈ Succ(s) do",
        "  if s' was never generated in search i then",
        "    g_i(s') ← ∞,   bp_i(s') ← NULL",
        "  if g_i(s') > g_i(s) + c(s, s') then",
        "    g_i(s') ← g_i(s) + c(s, s'),   bp_i(s') ← s",
        "    if s' ∉ CLOSED_i then",
        "      insert / update s' in OPEN_i with key(s', i)",
    ],
}
# only the lines that act differently; elsewhere IMHA* just has the index i on g, bp and CLOSED
CHANGED["imha"] = {("expand_state", k) for k in (1, 7, 8)}
CHANGED["smha"] = set()

LABELS = {"smha": "SMHA* (slides)", "one_closed": "SMHA* with one CLOSED list", "imha": "IMHA*"}


def fmt(x):
    if x == INF:
        return "∞"
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.3f}".rstrip("0").rstrip(".")


def dijkstra(inst, src):
    adj = adjacency(inst)
    d = {v: INF for v in inst["nodes"]}
    d[src] = 0.0
    pq = [(0.0, src)]
    while pq:
        dv, v = heapq.heappop(pq)
        if dv > d[v]:
            continue
        for u, c in adj[v]:
            if dv + c < d[u]:
                d[u] = dv + c
                heapq.heappush(pq, (d[u], u))
    return d


def adjacency(inst):
    adj = {v: [] for v in inst["nodes"]}
    for u, v, c in inst["edges"]:
        adj[u].append((v, c))
        adj[v].append((u, c))
    for v in adj:
        adj[v].sort()
    return adj


def is_consistent(inst, h):
    for u, v, c in inst["edges"]:
        if h[u] > c + h[v] + 1e-9 or h[v] > c + h[u] + 1e-9:
            return False
    return h[inst["goal"]] == 0


class Open:
    def __init__(self):
        self.d = {}

    def min_key(self):
        return min(self.d.values()) if self.d else INF

    def top(self):
        return min(self.d.items(), key=lambda kv: (kv[1], kv[0]))[0]


def run(inst, variant="smha", max_events=5000):
    w1, w2 = inst["w1"], inst["w2"]
    H = inst["h"]
    N = len(H) - 1
    adj = adjacency(inst)
    s0, sg = inst["start"], inst["goal"]
    gstar = dijkstra(inst, s0)
    shared = variant != "imha"
    nsearch = N + 1
    # g and bp: shared -> one dict; imha -> one per search
    G = [dict() for _ in range(1 if shared else nsearch)]
    BP = [dict() for _ in range(1 if shared else nsearch)]
    OPEN = [Open() for _ in range(nsearch)]
    if variant == "smha":
        CL = {"anchor": set(), "inad": set()}
    elif variant == "one_closed":
        one = set()
        CL = {"anchor": one, "inad": one}
    else:
        CL = {i: set() for i in range(nsearch)}
    expansions = []  # (state, search index, g at expansion)
    events = []
    result = {"status": "running"}
    cur = {"s": None, "sp": None, "i": None}

    def gi(i):
        return G[0] if shared else G[i]

    def bpi(i):
        return BP[0] if shared else BP[i]

    def key(s, i):
        return gi(i).get(s, INF) + w1 * H[i][s]

    def snapshot():
        snap = {
            "g": [{k: fmt(v) for k, v in g.items()} for g in G],
            "bp": [dict(b) for b in BP],
            "open": [{k: fmt(v) for k, v in sorted(o.d.items(), key=lambda kv: (kv[1], kv[0]))} for o in OPEN],
            "top": [o.top() if o.d else None for o in OPEN],
            "minkey": [fmt(o.min_key()) for o in OPEN],
            "closed": {str(k): sorted(v) for k, v in CL.items()},
            "exp": [list(e) for e in expansions],
            "s": cur["s"], "sp": cur["sp"], "i": cur["i"],
        }
        return snap

    def ev(fn, line, msg, major=False, **extra):
        if len(events) >= max_events:
            raise RuntimeError("event limit")
        e = {"fn": fn, "line": line, "msg": msg, "major": major}
        e.update(extra)
        e["snap"] = snapshot()
        events.append(e)

    # ---- init
    for i in range(len(G)):
        G[i][s0] = 0.0
        G[i][sg] = INF
        BP[i][s0] = None
        BP[i][sg] = None
    for i in range(nsearch):
        OPEN[i].d[s0] = key(s0, i)
    ev("init", 6 if variant != "imha" else 5, "init(): s_start is in every OPEN list", major=True)

    def closed_for_anchor():
        return CL["anchor"] if variant != "imha" else CL[0]

    def expand_state(s, i_exp):
        """i_exp: index of the search that expands (used by IMHA*; SMHA* updates all)."""
        cur["s"], cur["sp"] = s, None
        if shared:
            for o in OPEN:
                o.d.pop(s, None)
            ev("expand_state", 1, f"remove {s} from every OPEN list")
        else:
            OPEN[i_exp].d.pop(s, None)
            ev("expand_state", 1, f"remove {s} from OPEN_{i_exp}")
        g, bp = gi(i_exp), bpi(i_exp)
        gn, bn = ("g", "bp") if shared else (f"g_{i_exp}", f"bp_{i_exp}")
        for sp, c in adj[s]:
            cur["sp"] = sp
            ev("expand_state", 2, f"successor {sp} of {s}, c({s},{sp}) = {fmt(c)}")
            if sp not in g:
                g[sp] = INF
                bp[sp] = None
                ev("expand_state", 4, f"{sp} generated for the first time{'' if shared else f' in search {i_exp}'}: {gn}({sp}) = ∞")
            old = g[sp]
            new = g[s] + c
            improve = old > new + 1e-9
            ev("expand_state", 5, f"{gn}({sp}) = {fmt(old)} > {gn}({s}) + c = {fmt(new)}?  {'yes' if improve else 'no'}",
               test=improve, a=fmt(old), b=fmt(new))
            if not improve:
                continue
            g[sp] = new
            bp[sp] = s
            ev("expand_state", 6, f"{gn}({sp}) ← {fmt(new)},  {bn}({sp}) ← {s}", gnew=fmt(new), bpnew=s)
            if shared:
                inA = sp in CL["anchor"]
                ev("expand_state", 7, f"{sp} ∉ CLOSED{'_anchor' if variant == 'smha' else ''}?  {'no' if inA else 'yes'}",
                   test=not inA)
                if inA:
                    continue
                OPEN[0].d[sp] = key(sp, 0)
                ev("expand_state", 8, f"OPEN_0: {sp} with key {fmt(key(sp, 0))}")
                inI = sp in CL["inad"]
                ev("expand_state", 9, f"{sp} ∉ CLOSED{'_inad' if variant == 'smha' else ''}?  {'no' if inI else 'yes'}",
                   test=not inI)
                if inI:
                    continue
                for i in range(1, nsearch):
                    ki, k0 = key(sp, i), key(sp, 0)
                    ok = ki <= w2 * k0 + 1e-9
                    ev("expand_state", 11,
                       f"i = {i}: key({sp},{i}) = {fmt(ki)} ≤ w2·key({sp},0) = {fmt(w2 * k0)}?  {'yes' if ok else 'no'}",
                       test=ok, filt_i=i, a=fmt(ki), b=fmt(w2 * k0))
                    if ok:
                        OPEN[i].d[sp] = ki
                        ev("expand_state", 12, f"OPEN_{i}: {sp} with key {fmt(ki)}")
            else:
                inC = sp in CL[i_exp]
                ev("expand_state", 7, f"{sp} ∉ CLOSED_{i_exp}?  {'no' if inC else 'yes'}", test=not inC)
                if inC:
                    continue
                OPEN[i_exp].d[sp] = key(sp, i_exp)
                ev("expand_state", 8, f"OPEN_{i_exp}: {sp} with key {fmt(key(sp, i_exp))}")
        cur["sp"] = None

    def path_from(i):
        bp = bpi(i)
        p = [sg]
        while bp.get(p[-1]) is not None:
            p.append(bp[p[-1]])
        return p[::-1]

    done = False
    while not done:
        ok = OPEN[0].min_key() < INF
        cur["i"] = None
        ev("main", 2, f"OPEN_0.min_key() = {fmt(OPEN[0].min_key())} < ∞?  {'yes' if ok else 'no'}", test=ok)
        if not ok:
            result = {"status": "failure"}
            break
        for i in range(1, nsearch):
            cur["i"] = i
            mi, m0 = OPEN[i].min_key(), OPEN[0].min_key()
            gate = mi <= w2 * m0 + 1e-9
            ev("main", 4, f"i = {i}: OPEN_{i}.min_key() = {fmt(mi)} ≤ w2·OPEN_0.min_key() = {fmt(w2 * m0)}?  "
                          f"{'yes: search ' + str(i) if gate else 'no: anchor'}", major=True, test=gate,
               gate_i=i, a=fmt(mi), b=fmt(w2 * m0))
            q = i if gate else 0
            gg = (gi(q)).get(sg, INF)
            mq = OPEN[q].min_key()
            stop = gg <= mq + 1e-9
            L = 5 if gate else 12
            ev("main", L, f"g{'' if shared else '_' + str(q)}(s_goal) = {fmt(gg)} ≤ OPEN_{q}.min_key() = {fmt(mq)}?  "
                          f"{'yes' if stop else 'no'}", test=stop, term_q=q, a=fmt(gg), b=fmt(mq))
            if stop:
                if gg < INF:
                    p = path_from(q)
                    ec = {(u, v): c for u, v, c in inst["edges"]}
                    ec.update({(v, u): c for (u, v), c in list(ec.items())})
                    pc = sum(ec[(p[k], p[k + 1])] for k in range(len(p) - 1))
                    result = {"status": "solved", "cost": fmt(gg), "costv": gg, "path": p, "by": q,
                              "pathcost": fmt(pc), "pathcostv": pc}
                    gname = "g" if shared else f"g_{q}"
                    msg = f"terminate: path {'-'.join(p)} of cost {fmt(pc)}"
                    if abs(pc - gg) > 1e-9:
                        msg += f", while {gname}(s_goal) = {fmt(gg)}"
                    ev("main", 7 if gate else 14, msg, major=True)
                    done = True
                    break
                continue
            s = OPEN[q].top()
            cur["s"] = s
            ev("main", 9 if gate else 16, f"s ← OPEN_{q}.top() = {s} (key {fmt(OPEN[q].min_key())})", major=True,
               pop_q=q, pop_s=s)
            gexp = gi(q)[s]
            expand_state(s, q)
            expansions.append((s, q, fmt(gexp)))
            if variant == "imha":
                CL[q].add(s)
                cname = f"CLOSED_{q}"
            elif variant == "one_closed":
                CL["anchor"].add(s)
                cname = "CLOSED"
            else:
                CL["inad" if gate else "anchor"].add(s)
                cname = "CLOSED_inad" if gate else "CLOSED_anchor"
            cur["s"] = s
            ev("main", 10 if gate else 17, f"insert {s} to {cname}")
    return {"variant": variant, "label": LABELS[variant], "events": events, "result": result,
            "gstar": {k: fmt(v) for k, v in gstar.items()}, "gstar_goal": gstar[sg],
            "expansions": expansions}
