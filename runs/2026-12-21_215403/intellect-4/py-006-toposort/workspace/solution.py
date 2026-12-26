from __future__ import annotations

import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all nodes: those mentioned in edges always count,
    # plus any extra nodes given via `nodes`.
    node_set: set[str] = set()
    for a, b in edges:
        node_set.add(a)
        node_set.add(b)
    if nodes is not None:
        node_set.update(nodes)

    adj: dict[str, list[str]] = {n: [] for n in node_set}
    indeg: dict[str, int] = {n: 0 for n in node_set}

    for a, b in edges:
        if a == b:
            # A self-loop means a must come before itself -> cycle.
            return None
        adj[a].append(b)
        indeg[b] += 1

    # Kahn's algorithm with a min-heap: among all currently available
    # (in-degree 0) nodes, always pick the alphabetically first.
    heap = [n for n in node_set if indeg[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)

    # If not every node was placed, the remaining ones form a cycle.
    if len(result) != len(node_set):
        return None
    return result
