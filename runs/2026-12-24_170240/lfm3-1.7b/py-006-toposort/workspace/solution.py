import heapq
from collections import defaultdict

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all distinct nodes appearing in edges.
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    if nodes is not None:
        all_nodes.update(nodes)

    adj = defaultdict(set)
    indeg = {node: 0 for node in all_nodes}
    seen_edges = set()

    for a, b in edges:
        if a == b:          # self-loop -> cycle
            return None
        key = (a, b)
        if key not in seen_edges:
            seen_edges.add(key)
            adj[a].add(b)
            indeg[b] += 1

    heap = []
    for node in all_nodes:
        if indeg[node] == 0:
            heapq.heappush(heap, node)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj.get(node, []):
            indeg[neighbor] -= 1
            if indeg[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
