from __future__ import annotations

import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    edge_list = list(edges)

    all_nodes: set[str] = set()
    for a, b in edge_list:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    adj: dict[str, set[str]] = {node: set() for node in all_nodes}
    indegree: dict[str, int] = {node: 0 for node in all_nodes}

    for a, b in edge_list:
        if b not in adj[a]:
            adj[a].add(b)
            indegree[b] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(available)

    order: list[str] = []
    while available:
        node = heapq.heappop(available)
        order.append(node)

        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(available, nxt)

    if len(order) != len(all_nodes):
        return None
    return order
