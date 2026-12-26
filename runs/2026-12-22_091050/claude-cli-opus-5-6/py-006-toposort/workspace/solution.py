from __future__ import annotations

import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    """Return the lexicographically smallest topological order, or None on a cycle."""
    successors: dict[str, set[str]] = {n: set() for n in (nodes or [])}
    for a, b in edges:
        successors.setdefault(a, set()).add(b)
        successors.setdefault(b, set())

    indegree = {n: 0 for n in successors}
    for targets in successors.values():
        for b in targets:
            indegree[b] += 1

    heap = [n for n, d in indegree.items() if d == 0]
    heapq.heapify(heap)

    order: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for b in successors[node]:
            indegree[b] -= 1
            if indegree[b] == 0:
                heapq.heappush(heap, b)

    return order if len(order) == len(successors) else None
