import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Return the lexicographically smallest topological ordering of the graph,
    or None if the graph contains a cycle (including self-loops)."""

    # Collect all nodes
    all_nodes: set[str] = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    # Build adjacency list and indegree counts (deduplicate edges so
    # duplicate edges don't inflate indegrees)
    adj: dict[str, set[str]] = {n: set() for n in all_nodes}
    indeg: dict[str, int] = {n: 0 for n in all_nodes}

    for a, b in edges:
        if b not in adj[a]:
            adj[a].add(b)
            indeg[b] += 1

    # Min-heap of nodes with indegree 0
    heap: list[str] = [n for n in all_nodes if indeg[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for nxt in adj[node]:
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(all_nodes):
        return None  # cycle detected
    return result
