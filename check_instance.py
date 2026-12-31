# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Compare the algorithms on an instance, and check the condition of its exercise.

  python check_instance.py instances/Ex2.json [--as Ex2] [--ids ID1 ID2]

Prints expansions, path cost, g(s_goal) and queue operations of every algorithm (ties broken alphabetically, as in the
app). If the file is called Ex1, Ex2 or Ex3 (or with --as), it also checks the exercise's condition for 8 ways
to break ties and for both orders of h_1 and h_2, 16 runs in total; the condition must hold in all of them. With --ids
it checks that the weights are yours. Other files (say, try1.json) only get the table.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gen_hw3  # noqa: E402
import hw3_core as K  # noqa: E402


def table(inst):
    rows = [("SMHA* with h_1, h_2", "SMHA*", ("h1", "h2")), ("SMHA* with h_1 alone", "SMHA*", ("h1",)),
            ("SMHA* with h_2 alone", "SMHA*", ("h2",)), ("IMHA* with h_1, h_2", "IMHA*", ("h1", "h2")),
            ("SMHA*, one CLOSED list", "one-CLOSED", ("h1", "h2"))]
    S = inst["states"]
    opt = K.dijkstra(K.graph_of(inst), S.index(inst["start"]))[S.index(inst["goal"])]
    print(f"{len(S)} states, w1 = {inst['w1']}, w2 = {inst['w2']}, optimal cost {opt}, bound w1*w2*optimum = "
          f"{inst['w1'] * inst['w2'] * opt}")
    print(f"  {'':24s}{'expansions':>11s}{'path cost':>11s}{'g(s_goal)':>11s}{'queue ops':>11s}   path")
    for label, alg, hs in rows:
        r = K.run_instance(inst, alg, hs)
        print(f"  {label:24s}{r.n_expansions:11d}{r.cost:11d}{r.g_goal:11d}{r.queue_ops:11d}   "
              + "-".join(S[s] for s in r.path))


def report(name, r):
    for p in r["problems"]:
        print(f"{name}: PROBLEM: {p}")
    if r["holds"]:
        print(f"{name}: the condition holds in all {r['n_runs']} runs")
    else:
        print(f"{name}: the condition FAILS in {r['n_fail']} of {r['n_runs']} runs, e.g. with {r['fails']}")
    print(f"{name}: {'OK' if r['holds'] and not r['problems'] else 'NOT OK'}")


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("instance")
    ap.add_argument("--as", dest="name", choices=K.INSTANCES)
    ap.add_argument("--ids", nargs="+", metavar="ID")
    a = ap.parse_args(argv)
    w = K.kit_warning()
    if w:
        print(w)
    try:
        weights = gen_hw3.assignment(a.ids)["weights"] if a.ids else None
        inst = K.load_instance(a.instance)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"{a.instance}: {exc}")
        return 1
    table(inst)
    name = a.name or Path(a.instance).stem
    if name not in K.INSTANCES:
        return 0
    print(f"{name}: {K.CONDITIONS[name]}")
    if name == "Ex3" and not a.ids:
        print(f"{name}: pass --ids ID1 ID2 to check that the weights are yours")
    r = K.check_instance(name, inst, weights)
    report(name, r)
    return 0 if r["holds"] and not r["problems"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
