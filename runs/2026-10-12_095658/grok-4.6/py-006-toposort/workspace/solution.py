import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes else set()
    adj: dict[str, set[str]] = defaultdict(set)

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        if a == b:
            return None
        adj[a].add(b)

    in_degree: dict[str, int] = {n: 0 for n in all_nodes}
    for a, neighbors in adj.items():
        for b in neighbors:
            in_degree[b] += 1

    heap = [n for n in all_nodes if in_degree[n] == 0]
    heapq.heapify(heap)

    order: list[str] = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    if len(order) != len(all_nodes):
        return None
    return order
