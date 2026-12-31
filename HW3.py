# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Check your three instances, run the maps of Ex4, and write results.json and figs/Ex4.pdf.

  python HW3.py --ids ID1 [ID2]

results.json is written by this script only: never edit it by hand, since the grader reruns everything and compares.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gen_hw3  # noqa: E402
import hw3_core as K  # noqa: E402
from check_instance import report  # noqa: E402


def draw(summary, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.1))
    Ns = sorted(summary)
    for ax, q, lab in zip(axes, ("expansions", "queue_ops"), ("state expansions", "queue operations")):
        for k, name, col, mk in (("smha", "SMHA*", "#2b6cb0", "o"), ("imha", "IMHA*", "#d97706", "s")):
            ax.plot(Ns, [summary[N][k][q] for N in Ns], color=col, marker=mk, label=name)
        ax.set_xlabel("number of inadmissible heuristics N")
        ax.set_ylabel(f"{lab} (median of {K.MAPS} maps)")
        ax.set_xticks(Ns)
        ax.set_ylim(bottom=0)
        ax.grid(alpha=.3)
    axes[0].legend()
    fig.tight_layout()
    path.parent.mkdir(exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="+", required=True, metavar="ID")
    a = ap.parse_args(argv)
    try:
        asg = gen_hw3.assignment(a.ids)
    except ValueError as exc:
        ap.error(str(exc))
    w = K.kit_warning()
    if w:
        print(w)
    res = {"_comment": "Written by HW3.py; do not edit.", "kit_version": K.KIT_VERSION, "ids": asg["ids"],
           "assignment": asg, "instances": {}}
    for name in K.INSTANCES:
        f = HERE / "instances" / f"{name}.json"
        if not f.is_file():
            print(f"{name}: instances/{name}.json is missing")
            continue
        try:
            inst = K.load_instance(f)
        except (K.InstanceError, UnicodeDecodeError) as exc:
            print(f"{name}: ERROR: {exc}")
            continue
        r = K.check_instance(name, inst, asg["weights"])
        report(name, r)
        res["instances"][name] = {"digest": K.digest(inst), **r}
    runs = K.run_maps(asg["map_seed"])
    res["maps"] = runs
    (HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    s = K.map_summary(runs)
    print(f"Ex4: medians over {K.MAPS} maps (w1 = {K.W4[0]}, w2 = {K.W4[1]})")
    print(f"  {'':4s}{'expansions':>22s}{'queue operations':>24s}{'path cost / optimum':>24s}")
    print(f"  {'N':4s}" + f"{'SMHA*':>11s}{'IMHA*':>11s}" + f"{'SMHA*':>13s}{'IMHA*':>11s}" * 2)
    for N, v in s.items():
        print(f"  {N:<4d}" + f"{v['smha']['expansions']:11.1f}{v['imha']['expansions']:11.1f}"
              + f"{v['smha']['queue_ops']:13.1f}{v['imha']['queue_ops']:11.1f}"
              + f"{v['smha']['ratio']:13.3f}{v['imha']['ratio']:11.3f}")
    try:
        draw(s, HERE / "figs" / "Ex4.pdf")
        print("Wrote results.json and figs/Ex4.pdf")
    except ImportError as exc:
        print(f"Wrote results.json; no figure ({exc}): pip install -r requirements.txt")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
