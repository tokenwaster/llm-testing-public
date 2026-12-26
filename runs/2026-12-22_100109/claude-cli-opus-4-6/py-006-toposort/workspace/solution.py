import heapq
from collections import defaultdict

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set()
    if nodes:
        all_nodes.update(nodes)
    for a, b in edges:
        all_nodes.update((a, b))

    in_degree: dict[str, int] = {n: 0 for n in all_nodes}
    graph: dict[str, set[str]] = defaultdict(set)

    for a, b in edges:
        if a == b:
            return None
        if b not in graph[a]:
            graph[a].add(b)
            in_degree[b] += 1

    heap = [n for n in all_nodes if in_degree[n] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for nb in graph[n]:
            in_degree[nb] -= 1
            if in_degree[nb] == 0:
                heapq.heappush(heap, nb)

    return result if len(result) == len(all_nodes) else None
