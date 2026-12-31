# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Draw one of your maps of Ex4, with the states that each algorithm expands.

  python draw_map.py --ids ID1 [ID2] [--map 0] [--N 4]

Writes figs/map_<map>_N<N>.png: walls in black, start and goal, and each expanded cell in the colour of the search that
expanded it last (grey: the anchor).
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
import mha  # noqa: E402

COLORS = ("#a0aec0", "#d97706", "#2f855a", "#805ad5", "#c53030")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="+", required=True, metavar="ID")
    ap.add_argument("--map", type=int, default=0, choices=range(K.MAPS))
    ap.add_argument("--N", type=int, default=K.TRAPS, choices=range(1, K.TRAPS + 1))
    a = ap.parse_args(argv)
    try:
        asg = gen_hw3.assignment(a.ids)
    except ValueError as exc:
        ap.error(str(exc))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, Rectangle
    graph, s, t, H, cells, wall = K.make_map(asg["map_seed"] + a.map)
    fig, axes = plt.subplots(2, 1, figsize=(9, 6))
    for ax, alg in zip(axes, ("SMHA*", "IMHA*")):
        r = mha.run(graph, s, t, H[:a.N + 1], *K.W4, alg)
        for x, y in wall:
            ax.add_patch(Rectangle((x - .5, y - .5), 1, 1, color="black"))
        for v, i, _ in r.expansions:
            x, y = cells[v]
            ax.add_patch(Rectangle((x - .5, y - .5), 1, 1, color=COLORS[i], alpha=.8, lw=0))
        ax.plot(*zip(*(cells[v] for v in r.path)), color="black", lw=1.2)
        for v, lab in ((s, "S"), (t, "G")):
            ax.text(*cells[v], lab, ha="center", va="center", weight="bold")
        ax.set(xlim=(-.5, K.WIDTH - .5), ylim=(-.5, K.HEIGHT - .5), aspect="equal", xticks=[], yticks=[],
               title=f"{alg}, N = {a.N}: {r.n_expansions} expansions, {r.queue_ops} queue operations")
    axes[0].legend(handles=[Patch(color=c, label="anchor" if i == 0 else f"search {i}")
                            for i, c in enumerate(COLORS[:a.N + 1])], ncols=5, loc="lower center",
                   bbox_to_anchor=(.5, 1.12), frameon=False)
    out = HERE / "figs" / f"map_{a.map}_N{a.N}.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=130, bbox_inches="tight")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
