from __future__ import annotations

import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes is not None else set()

    for u, v in edges:
        if u == v:
            return None
        all_nodes.add(u)
        all_nodes.add(v)

    adj: dict[str, set[str]] = {node: set() for node in all_nodes}
    in_degree: dict[str, int] = {node: 0 for node in all_nodes}

    for u, v in edges:
        if v not in adj[u]:
            adj[u].add(v)
            in_degree[v] += 1

    heap: list[str] = [node for node, deg in in_degree.items() if deg == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    if len(result) != len(all_nodes):
        return None

    return result
