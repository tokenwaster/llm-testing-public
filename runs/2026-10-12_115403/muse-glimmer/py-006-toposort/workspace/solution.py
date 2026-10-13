import heapq
from typing import list as ListTuple

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes = set()
    edge_set = set()

    for a, b in edges:
        if a == b:
            return None
        edge_set.add((a, b))
        all_nodes.add(a)
        all_nodes.add(b)

    if nodes is not None:
        all_nodes.update(nodes)

    adj = {node: [] for node in all_nodes}
    indeg = {node: 0 for node in all_nodes}

    for a, b in edge_set:
        adj[a].append(b)
        indeg[b] += 1

    heap = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)

    if len(result) != len(all_nodes):
        return None
    return result
