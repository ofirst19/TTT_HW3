# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""Check an HW3 submission zip before you upload it.

  python check_submission.py HW3_<ID1>_<ID2>.zip     (or HW3_<ID>.zip alone)

The zip holds, at its root (not inside a folder): answers.txt, results.json (written by python HW3.py) and
instances/Ex1.json, Ex2.json, Ex3.json. The check prints every problem and exits with 0 only if there are
none. Warnings do not fail the check, but they can cost points. A zip that fails this check is not graded and earns 0.
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import gen_hw3  # noqa: E402
import hw3_core as K  # noqa: E402

NAME_RE = re.compile(r"^HW3_(\d+)(?:_(\d+))?\.zip$")
REQUIRED = ("answers.txt", "results.json")


def check(zpath):
    problems, warnings = [], []
    zpath = Path(zpath)
    ids = None
    m = NAME_RE.match(zpath.name)
    if not m:
        problems.append(f"the file name {zpath.name} should be HW3_ID1_ID2.zip (or HW3_ID.zip)")
    else:
        raw = [x for x in m.groups() if x]
        try:
            ids = gen_hw3.normalize_ids(raw)
            if raw != ids:
                problems.append(f"the IDs in the file name should be nine digits each, in increasing order: HW3_{'_'.join(ids)}.zip")
        except ValueError as exc:
            problems.append(f"the IDs in the file name: {exc}")
    try:
        z = zipfile.ZipFile(zpath)
    except (OSError, zipfile.BadZipFile) as exc:
        return problems + [f"cannot open {zpath} as a zip: {exc}"], warnings
    with z:
        names = {n for n in z.namelist() if not n.endswith("/") and not re.search(r"__MACOSX|\.DS_Store", n)}
        if "answers.txt" not in names and any(n.endswith("/answers.txt") for n in names):
            problems.append("the files are inside a folder: they must be at the zip's root")
        problems += [f"missing: {f}" for f in REQUIRED if f not in names]
        if "answers.txt" in names:
            try:
                _, p, w = K.parse_answers(z.read("answers.txt").decode("utf-8-sig"))
                problems += p
                warnings += w
            except UnicodeDecodeError:
                problems.append("answers.txt is not UTF-8 text")
        res = None
        if "results.json" in names:
            try:
                res = json.loads(z.read("results.json").decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                problems.append(f"results.json is not valid JSON: {exc}")
        if res is not None and not isinstance(res, dict):
            problems.append("results.json was not written by HW3.py")
        elif res is not None:
            asg = gen_hw3.assignment(ids) if ids else None
            if ids and res.get("ids") != ids:
                problems.append(f"results.json belongs to the IDs {res.get('ids')}, not to {ids} of the file name")
            elif asg and res.get("assignment") != asg:
                problems.append("results.json: the assignment does not match gen_hw3.py for these IDs")
            if res.get("kit_version") != K.KIT_VERSION:
                problems.append(f"results.json was written by kit version {res.get('kit_version')}, not {K.KIT_VERSION}: rerun HW3.py")
            if asg and res.get("maps") != K.run_maps(asg["map_seed"]):
                problems.append("results.json: the map runs of Ex4 do not reproduce; rerun HW3.py with the original kit")
            recs = res.get("instances") if isinstance(res.get("instances"), dict) else {}
            for name in K.INSTANCES:
                f = f"instances/{name}.json"
                if f not in names:
                    warnings.append(f"{f} is missing: its points are 0")
                    continue
                try:
                    inst = K.parse_instance(json.loads(z.read(f).decode("utf-8-sig")))
                except (ValueError, UnicodeDecodeError) as exc:
                    problems.append(f"{f}: {exc} (fix it, or leave it out)")
                    continue
                if (recs.get(name) or {}).get("digest") != K.digest(inst):
                    problems.append(f"{f} changed after results.json was written: rerun HW3.py")
                r = K.check_instance(name, inst, asg["weights"] if asg else None)
                if r["problems"] or not r["holds"]:
                    warnings.append(f"{name} does not satisfy its condition: " + "; ".join(r["problems"] + ([r["fails"]] if r["fails"] else [])))
    return problems, warnings


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except Exception:
            pass
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    w = K.kit_warning()
    if w:
        print(w)
    problems, warnings = check(argv[0])
    for x in warnings:
        print(f"WARNING: {x}")
    for x in problems:
        print(f"PROBLEM: {x}")
    if problems:
        print(f"{Path(argv[0]).name} FAILS the check ({len(problems)} problem(s)): it would not be graded.")
        return 1
    print(f"{Path(argv[0]).name} passes the check" + (f" ({len(warnings)} warning(s))." if warnings else "."))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
