# =============================================================================
# DO NOT EDIT. This kit file is replaced by the original when your submission
# is graded (236767 HW3, kit version 1.0).
# =============================================================================
"""SMHA* and IMHA*, line by line as in the handout's pseudocode.

run(graph, start, goal, H, w1, w2, algorithm, order=None) -> Result

  graph      a list: graph[s] is the list of (s', cost) of state s; states are 0, 1, ..., n-1
  H          [h_0, h_1, ..., h_N], each a list with one value per state; h_0 is the anchor's
  algorithm  "SMHA*"      one g and bp for all searches, CLOSED_anchor and CLOSED_inad
             "IMHA*"      search i has its own g_i, bp_i and CLOSED_i
             "one-CLOSED" SMHA* with a single CLOSED list instead of two
  order      how ties between equal keys are broken: order[s] is the rank of s (default: s itself)

Result.expansions  list of (state, search, g of the state when it was expanded)
Result.g_goal      the g(s_goal) that the termination test used (math.inf if there is no path)
Result.path        the path that the back pointers return, from start to goal (None if there is none)
Result.cost        the cost of that path
Result.queue_ops   insertions, key updates and removals, over all OPEN lists
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field

INF = math.inf
ALGORITHMS = ("SMHA*", "IMHA*", "one-CLOSED")


class Open:
    """An OPEN list: a priority queue whose entries can be updated and removed. ops counts both."""

    def __init__(self, order):
        self.key, self.heap, self.order, self.ops = {}, [], order, 0

    def insert(self, s, key):                       # insert s, or update its key
        self.key[s] = key
        heapq.heappush(self.heap, (key, self.order[s], s))
        self.ops += 1

    def remove(self, s):
        if s in self.key:
            del self.key[s]
            self.ops += 1

    def _clean(self):                               # drop entries that were updated or removed
        while self.heap and self.key.get(self.heap[0][2]) != self.heap[0][0]:
            heapq.heappop(self.heap)

    def min_key(self):
        self._clean()
        return self.heap[0][0] if self.heap else INF

    def top(self):
        self._clean()
        return self.heap[0][2]


@dataclass
class Result:
    expansions: list = field(default_factory=list)
    g_goal: float = INF
    path: list | None = None
    cost: float = INF
    queue_ops: int = 0
    terminated_by: int | None = None

    @property
    def n_expansions(self):
        return len(self.expansions)


def run(graph, start, goal, H, w1, w2, algorithm, order=None) -> Result:
    if algorithm not in ALGORITHMS:
        raise ValueError(f"unknown algorithm {algorithm!r}: use one of {ALGORITHMS}")
    imha = algorithm == "IMHA*"
    n = len(H)                                      # searches 0 (the anchor), 1, ..., N
    N = n - 1
    order = order or range(len(graph))
    # g[i], bp[i] belong to search i; in SMHA* they are all the same dictionary
    g = [{start: 0} for _ in range(n)] if imha else [{start: 0}] * n
    bp = [{start: None} for _ in range(n)] if imha else [{start: None}] * n
    OPEN = [Open(order) for _ in range(n)]
    if imha:
        CLOSED = [set() for _ in range(n)]
    else:
        CLOSED_anchor = set()
        CLOSED_inad = CLOSED_anchor if algorithm == "one-CLOSED" else set()
    res = Result()

    def key(s, i):
        return g[i][s] + w1 * H[i][s]

    def expand_state_smha(s):
        for i in range(n):
            OPEN[i].remove(s)
        for t, c in graph[s]:
            if g[0].get(t, INF) > g[0][s] + c:
                g[0][t] = g[0][s] + c
                bp[0][t] = s
                if t not in CLOSED_anchor:
                    OPEN[0].insert(t, key(t, 0))
                    if t not in CLOSED_inad:
                        for i in range(1, n):
                            if key(t, i) <= w2 * key(t, 0):
                                OPEN[i].insert(t, key(t, i))

    def expand_state_imha(s, i):
        OPEN[i].remove(s)
        for t, c in graph[s]:
            if g[i].get(t, INF) > g[i][s] + c:
                g[i][t] = g[i][s] + c
                bp[i][t] = s
                if t not in CLOSED[i]:
                    OPEN[i].insert(t, key(t, i))

    def finish(i):
        res.g_goal, res.terminated_by = g[i][goal], i
        path = [goal]
        while bp[i][path[-1]] is not None:
            path.append(bp[i][path[-1]])
        res.path = path[::-1]
        res.cost = sum(min(c for t, c in graph[a] if t == b) for a, b in zip(res.path, res.path[1:]))
        res.queue_ops = sum(o.ops for o in OPEN)
        return res

    for i in range(n):
        OPEN[i].insert(start, key(start, i))
    while OPEN[0].min_key() < INF:
        for i in range(1, N + 1):
            a = i if OPEN[i].min_key() <= w2 * OPEN[0].min_key() else 0     # the search that acts
            if g[a].get(goal, INF) <= OPEN[a].min_key():
                if g[a].get(goal, INF) < INF:
                    return finish(a)
            else:
                s = OPEN[a].top()
                res.expansions.append((s, a, g[a][s]))
                if imha:
                    expand_state_imha(s, a)
                    CLOSED[a].add(s)
                else:
                    expand_state_smha(s)
                    (CLOSED_inad if a else CLOSED_anchor).add(s)
    res.queue_ops = sum(o.ops for o in OPEN)
    return res
