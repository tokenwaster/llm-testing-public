import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all nodes
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes:
        all_nodes.update(nodes)

    # Build adjacency list (outgoing) and in-degree, using unique edges to avoid duplicates.
    unique_edges = set(edges)
    adj = {n: set() for n in all_nodes}
    in_degree = {n: 0 for n in all_nodes}

    for a, b in unique_edges:
        adj[a].add(b)
        in_degree[b] += 1

    # Kahn's algorithm with min-heap for lexicographically smallest order
    heap = []
    for n in all_nodes:
        if in_degree[n] == 0:
            heapq.heappush(heap, n)

    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for b in adj[n]:
            in_degree[b] -= 1
            if in_degree[b] == 0:
                heapq.heappush(heap, b)

    if len(result) != len(all_nodes):
        return None
    return result
