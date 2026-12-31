# HW3 kit: Multi-Heuristic A\* (236767, Winter 2026-27)

You do not implement an algorithm in HW3. The kit holds SMHA\* and IMHA\*, an app that replays them line by line, and the tools that check your instances. The handout (HW3.pdf) is the authority on the exercises, points and deadlines; this file explains how to run the kit (version 1.0).

## What is in the kit

| File | What it does | May you edit it? |
| --- | --- | --- |
| `mha_app.html` | The app of Part A. Open it in a browser; no installation or network needed. | No |
| `mha.py` | SMHA\* and IMHA\*. Read it: it follows the pseudocode. | No (DO NOT EDIT) |
| `view.py` | Opens an instance of yours in the app. | No (DO NOT EDIT) |
| `check_instance.py` | Compares the algorithms on an instance and checks its exercise's condition. | No (DO NOT EDIT) |
| `gen_hw3.py` | Your weights (Ex3) and map seed (Ex4). | No (DO NOT EDIT) |
| `HW3.py` | Checks your three instances, runs the maps of Ex4, writes `results.json` and `figs/Ex4.pdf`. | No (DO NOT EDIT) |
| `draw_map.py` | Draws a map of Ex4 with the states each search expands. | No (DO NOT EDIT) |
| `instances/` | `example.json` (the app's instance) and `Ex2.json` (the graph of Ex2, in which you choose four values). Your instances go here. | Yes: your work goes here |
| `answers.txt` | A skeleton of your written answers and your AI declaration. There is no report. | Yes: fill it in |
| `make_submission.py`, `check_submission.py` | Build your zip and check it. | No (DO NOT EDIT) |
| `hw3_core.py`, `app/` | Used by the tools above. | No (DO NOT EDIT) |
| `requirements.txt`, `MANIFEST.json` | Pinned packages; fingerprints of the original files. | No |

Files marked DO NOT EDIT are replaced by the originals when we grade. To experiment, copy one to a new name.

## Setup

Use Python 3.12. Only the figures of Ex4 need a package (matplotlib); everything else runs on plain Python.

```
python -m venv .venv                    (Windows: py -3.12 -m venv .venv)
source .venv/bin/activate               (Windows: call .venv\Scripts\python.exe instead of python below)
pip install -r requirements.txt
```

## The workflow

`ID1 ID2` are the IDs of the pair (a student working alone passes one), each as its own argument.

```
python gen_hw3.py --ids ID1 ID2                                  your weights and map seed
copy instances\example.json instances\Ex1.json                  (cp on Linux, macOS), then edit it
(Ex2: edit the given instances/Ex2.json)
python view.py instances/Ex1.json                               replay it in the app
python view.py instances/Ex2.json --alone h1                    the same with h_1 alone (or h2)
python check_instance.py instances/Ex1.json --ids ID1 ID2       compare the algorithms, check the condition
python HW3.py --ids ID1 ID2                                      check all three, run Ex4, write results.json
python draw_map.py --ids ID1 ID2 --map 0 --N 4                   see one map of Ex4
python make_submission.py --ids ID1 ID2                          build HW3_ID1_ID2.zip and check it
```

A file with any other name (`instances/try1.json`) works with `view.py` and `check_instance.py` too; it is not checked against a condition and not submitted.

## Instances

An instance is a JSON file. Keys that start with `_` are comments.

| Key | Meaning |
| --- | --- |
| `states` | the names of the states, one or two letters or digits each |
| `edges` | `[state, state, cost]`; undirected, cost an integer from 1 to 20 |
| `start`, `goal` | two different states |
| `w1`, `w2` | integers from 1 to 5 (in Ex2, both 2; in Ex3, your pair's weights) |
| `h0` | the anchor's heuristic: one integer per state, consistent, 0 at the goal |
| `h1`, `h2` | the two inadmissible heuristics: any integers from 0 to 100, 0 at the goal |
| `layout` | optional positions for the drawing, x from 0 to 10 and y from 0 to 5.4 |

`h0` is consistent if |h0(u) - h0(v)| is at most c(u, v) for every edge; `h0` = 0 everywhere is always allowed. The tools say what is wrong with a file they cannot use.

**Ties.** When two states in an OPEN list have the same smallest key, something must decide between them. The app and the table of `check_instance.py` take the alphabetically first. An exercise's condition must hold for 8 different ways to break ties and with h_1 and h_2 as given and swapped, 16 runs in total, so that it shows a property of the algorithms and not luck. If it fails only in some runs, look for equal keys in the queues and change a heuristic value.

**Queue operations** are insertions, key updates and removals, summed over all OPEN lists.

## Submission

`make_submission.py` builds `HW3_ID1_ID2.zip` with `answers.txt`, `results.json` and your three instances, and runs `check_submission.py` on it. A zip that fails the check is not graded and earns 0 points.
