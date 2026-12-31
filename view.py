# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Open an instance of yours in the app.

  python view.py instances/Ex2.json [--alone h1|h2] [--out FILE.html] [--no-open]

Runs SMHA*, SMHA* with one CLOSED list, and IMHA* on the instance, and writes a page that replays them step by
step (default: views/<name>.html), then opens it in your browser. Ties are broken alphabetically. The instance may
hold "layout": {"A": [x, y], ...} (x from 0 to 10, y from 0 to 5); otherwise view.py places the states itself.
With --alone h1 (or h2), the runs have one inadmissible search, search 1, which uses that heuristic (N = 1).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import webbrowser
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import hw3_core as K  # noqa: E402
from app import trace_core as T  # noqa: E402


def _cross(p, q, r, s):
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0


def _seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def auto_layout(inst, iters=6000):
    """Place the states so that few edges cross: simulated annealing from a fixed seed."""
    S, E = inst["states"], [e[:2] for e in inst["edges"]]
    rng = random.Random(1)
    slots = [(x * 1.0, y * 1.7) for x in range(0, 11) for y in range(4)]
    pos = dict(zip(S, rng.sample(slots, len(S))))

    def cost(P):
        c = 0.0
        for i, (a, b) in enumerate(E):
            c += .15 * math.dist(P[a], P[b])
            for d, e in E[i + 1:]:
                if len({a, b, d, e}) == 4 and _cross(P[a], P[b], P[d], P[e]):
                    c += 5
            for v in S:
                if v not in (a, b):
                    c += 6 * max(0, .8 - _seg_dist(P[v], P[a], P[b]))
        for i, u in enumerate(S):
            for v in S[i + 1:]:
                c += 4 * max(0, 2.2 - math.dist(P[u], P[v]))
        return c + .3 * P[inst["start"]][0] + .3 * (10 - P[inst["goal"]][0])

    cur = cost(pos)
    best, bp = cur, dict(pos)
    for k in range(iters):
        temp = 3 * (1 - k / iters) + .02
        q = dict(pos)
        v = rng.choice(S)
        slot = rng.choice(slots)
        other = next((u for u in S if q[u] == slot), None)
        if other:
            q[other] = q[v]
        q[v] = slot
        c = cost(q)
        if c < cur or rng.random() < math.exp((cur - c) / temp):
            pos, cur = q, c
            if c < best:
                best, bp = c, dict(q)
    return {s: list(p) for s, p in bp.items()}


def build_page(inst, title, checkpoints=(), own=True, alone=None) -> str:
    """The app's page for a checked instance (K.parse_instance)."""
    lay = inst.get("layout")
    if not (isinstance(lay, dict) and set(lay) == set(inst["states"])):
        lay = auto_layout(inst)
    ti = {"nodes": lay, "layout": lay, "edges": inst["edges"], "start": inst["start"], "goal": inst["goal"],
          "h": [inst["h0"], inst[alone]] if alone else [inst["h0"], inst["h1"], inst["h2"]],
          "w1": inst["w1"], "w2": inst["w2"]}
    traces = {v: T.run(ti, v) for v in ("smha", "one_closed", "imha")}
    gs = T.dijkstra(ti, inst["start"])
    data = {"inst": ti, "own": own, "gstar": {k: T.fmt(v) for k, v in gs.items()}, "gstar_goal": gs[inst["goal"]],
            "pseudo": T.PSEUDO, "changed": {v: sorted(f"{f}:{n}" for f, n in s) for v, s in T.CHANGED.items()},
            "traces": {v: {"label": t["label"], "events": t["events"], "result": t["result"]} for v, t in traces.items()},
            "checkpoints": list(checkpoints)}
    if alone:
        data["hnames"] = ["h_0", f"h_{alone[1]}"]
    tpl = (HERE / "app" / "page_template.html").read_text(encoding="utf-8")
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return tpl.replace("__TITLE__", title).replace("/*__DATA__*/null", js)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("instance")
    ap.add_argument("--alone", choices=("h1", "h2"), help="run with this inadmissible heuristic only")
    ap.add_argument("--out")
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args(argv)
    src = Path(a.instance)
    try:
        inst = K.load_instance(src)
    except (OSError, UnicodeDecodeError, K.InstanceError) as exc:
        print(f"{src}: {exc}")
        return 1
    out = Path(a.out) if a.out else HERE / "views" / f"{src.stem}{'_' + a.alone if a.alone else ''}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build_page(inst, f"MHA* on {src.stem}" + (f", h_{a.alone[1]} alone" if a.alone else ""), alone=a.alone), encoding="utf-8", newline="\n")
    print(f"Wrote {out}")
    if not a.no_open:
        webbrowser.open(out.resolve().as_uri())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
