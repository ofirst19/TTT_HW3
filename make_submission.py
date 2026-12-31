# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Build HW3_<ID1>_<ID2>.zip (or HW3_<ID>.zip) in the kit folder and run check_submission.py on it.

  python make_submission.py --ids ID1 [ID2]

It takes answers.txt, results.json and instances/Ex1.json, Ex2.json, Ex3.json from the kit folder.
"""
from __future__ import annotations

import argparse
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gen_hw3  # noqa: E402
import hw3_core as K  # noqa: E402
import check_submission  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ids", nargs="+", required=True, metavar="ID")
    a = ap.parse_args(argv)
    try:
        ids = gen_hw3.normalize_ids(a.ids)
    except ValueError as exc:
        ap.error(str(exc))
    hint = {"results.json": "run python HW3.py --ids " + " ".join(ids),
            "answers.txt": "restore it from the kit"}
    missing = [f for f in check_submission.REQUIRED if not (HERE / f).is_file()]
    for f in missing:
        print(f"Missing: {f} ({hint[f]})")
    if missing:
        return 1
    files = list(check_submission.REQUIRED) + [f"instances/{n}.json" for n in K.INSTANCES if (HERE / "instances" / f"{n}.json").is_file()]
    out = HERE / ("HW3_" + "_".join(ids) + ".zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(HERE / f, f)
    print(f"Wrote {out} ({len(files)} files)", flush=True)
    return check_submission.main([str(out)])


if __name__ == "__main__":
    raise SystemExit(main())
