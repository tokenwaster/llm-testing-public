import heapq
from collections import defaultdict


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes is not None else set()
    adj: dict[str, set[str]] = defaultdict(set)
    in_degree: dict[str, int] = defaultdict(int)

    for u, v in edges:
        all_nodes.add(u)
        all_nodes.add(v)
        if v not in adj[u]:
            adj[u].add(v)
            in_degree[v] += 1

    heap: list[str] = [node for node in all_nodes if in_degree[node] == 0]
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
