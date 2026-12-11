"""Shortest Path Blitz solver.

The grader drops one case file into /input and expects the answers in
/output/<id>.out. Each query asks for the cheapest directed path from s
to t (edge weights are non-negative integers, exact arithmetic only), or
-1 when t is unreachable, with 0 for s == t.

The work is organised around the sources: queries sharing a source are
answered by one Dijkstra run from that source, stopping early once all
of that source's targets are settled. Distances live in a pair of arrays
shared across sources, with a per-source generation stamp, so a new
source costs O(1) to start instead of a fresh O(N) reset.
"""

import os
from collections import defaultdict
from heapq import heappop, heappush


def load_case(path):
    """Read every integer of the case file in one pass."""
    with open(path, "rb") as handle:
        return list(map(int, handle.read().split()))


def build_graph(numbers, node_count, edge_count):
    """Adjacency lists, plus the index where the queries begin."""
    neighbours = [[] for _ in range(node_count)]
    cursor = 3
    for _ in range(edge_count):
        u, v, w = numbers[cursor], numbers[cursor + 1], numbers[cursor + 2]
        cursor += 3
        neighbours[u].append((v, w))
    return neighbours, cursor


def collect_queries(numbers, cursor, query_count):
    """Group query indices by source, then by target: {s: {t: [qi]}}."""
    by_source = defaultdict(lambda: defaultdict(list))
    for qi in range(query_count):
        s, t = numbers[cursor], numbers[cursor + 1]
        cursor += 2
        by_source[s][t].append(qi)
    return by_source


def dijkstra_from(source, targets, neighbours, dist, seen, stamp):
    """Shortest distances from source to each of its targets.

    Returns a {target: distance} map; missing targets are unreachable.
    """
    found = {}
    if source in targets:
        found[source] = 0
    wanted = set(targets) - {source}
    if not wanted:
        return found

    dist[source] = 0
    seen[source] = stamp
    heap = [(0, source)]
    while heap:
        d, u = heappop(heap)
        if d != dist[u]:
            continue  # stale heap entry from an earlier relaxation
        if u in wanted:
            found[u] = d
            wanted.discard(u)
            if not wanted:
                return found
        for v, w in neighbours[u]:
            nd = d + w
            if seen[v] != stamp or nd < dist[v]:
                dist[v] = nd
                seen[v] = stamp
                heappush(heap, (nd, v))
    return found


def solve(in_path, out_path):
    numbers = load_case(in_path)
    n, m, q = numbers[0], numbers[1], numbers[2]
    neighbours, cursor = build_graph(numbers, n, m)
    by_source = collect_queries(numbers, cursor, q)

    answers = [""] * q
    dist = [0] * n          # valid only where seen[node] == stamp
    seen = [0] * n          # generation stamp per node
    stamp = 0
    for source, targets in by_source.items():
        stamp += 1
        reached = dijkstra_from(source, targets, neighbours, dist, seen, stamp)
        for target, qids in targets.items():
            value = str(reached[target]) if target in reached else "-1"
            for qi in qids:
                answers[qi] = value

    with open(out_path, "wb") as handle:
        handle.write("\n".join(answers).encode())
        handle.write(b"\n")


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = sorted(nm for nm in os.listdir(in_dir) if nm.endswith(".in"))
    if not names:  # fall back to whatever single file is there
        names = sorted(os.listdir(in_dir))
    name = names[0]
    os.makedirs(out_dir, exist_ok=True)
    solve(os.path.join(in_dir, name),
          os.path.join(out_dir, name[:-3] + ".out"))


if __name__ == "__main__":
    main()
