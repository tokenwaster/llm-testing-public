from __future__ import annotations

import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    unique_edges = set(edges)
    all_nodes = set(nodes or [])

    for a, b in unique_edges:
        all_nodes.add(a)
        all_nodes.add(b)

    graph: dict[str, list[str]] = {node: [] for node in all_nodes}
    indegree: dict[str, int] = {node: 0 for node in all_nodes}

    for a, b in unique_edges:
        graph[a].append(b)
        indegree[b] += 1

    ready = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)

    order: list[str] = []

    while ready:
        node = heapq.heappop(ready)
        order.append(node)

        for neighbor in graph[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(ready, neighbor)

    return order if len(order) == len(all_nodes) else None
