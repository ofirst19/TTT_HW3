# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Your pair's assignment for HW3.

  python gen_hw3.py --ids ID1 [ID2]

Prints the weights w1 and w2 of your instance in Ex3, and the seed of your maps in Ex4. The IDs are sorted
internally, so their order does not matter; a student working alone passes one ID. Pass each ID as its own argument
(--ids 123456789 987654321).
"""
from __future__ import annotations

import argparse
import hashlib
import random
import re

WEIGHTS = ((2, 2), (2, 3), (3, 2), (3, 3))
SEED_STEP, SEED_SLOTS = 1000, 899
ID_DIGITS = 9


def normalize_id(i) -> str:
    """One ID as nine digits; raises ValueError, saying what is wrong."""
    s = str(i).strip()
    if not s:
        raise ValueError("an ID is empty: pass one or two IDs, e.g. --ids 123456789 987654321")
    if re.search(r"[,;\s]", s):
        raise ValueError(f"{s!r} contains a comma, a semicolon, or a space: pass each ID as its own argument, "
                         "separated by a space (--ids 123456789 987654321)")
    if s[0] in "'\"" or s[-1] in "'\"":
        raise ValueError(f"the ID {s} is quoted: pass the digits alone (--ids 123456789 987654321)")
    if not re.fullmatch(r"[0-9]+", s):
        raise ValueError(f"the ID {s!r} is not all digits: pass your ID, at most {ID_DIGITS} digits 0-9")
    if len(s) > ID_DIGITS:
        raise ValueError(f"the ID {s} has {len(s)} digits; an ID has at most {ID_DIGITS} digits (if you joined two "
                         "IDs, pass them as two arguments: --ids 123456789 987654321)")
    return s.zfill(ID_DIGITS)


def normalize_ids(ids) -> list[str]:
    """The sorted, nine-digit IDs of a student or a pair; raises ValueError."""
    if isinstance(ids, (str, int)):
        ids = [ids]
    ids = list(ids)
    if not 1 <= len(ids) <= 2:
        raise ValueError(f"pass one or two IDs, not {len(ids)}")
    out = sorted(normalize_id(i) for i in ids)
    if len(out) == 2 and out[0] == out[1]:
        raise ValueError(f"the two IDs are the same ({out[0]}): a student working alone passes one ID")
    return out


def _rng(ids, purpose: str) -> random.Random:
    key = "|".join(normalize_ids(ids)) + "|HW3|" + purpose
    return random.Random(int(hashlib.sha256(key.encode()).hexdigest()[:16], 16))


def assignment(ids) -> dict:
    ids = normalize_ids(ids)
    return {"ids": ids, "weights": list(WEIGHTS[_rng(ids, "weights").randrange(len(WEIGHTS))]),
            "map_seed": SEED_STEP * (1 + _rng(ids, "maps").randrange(SEED_SLOTS))}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="HW3: your weights and map seed (236767).")
    ap.add_argument("--ids", nargs="+", required=True, metavar="ID")
    a = ap.parse_args(argv)
    try:
        asg = assignment(a.ids)
    except ValueError as exc:
        ap.error(str(exc))
    print(f"HW3 assignment of {' '.join(asg['ids'])}:")
    print(f"  Ex3       weights   w1 = {asg['weights'][0]}, w2 = {asg['weights'][1]}")
    print(f"  Ex4       map seed  {asg['map_seed']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
