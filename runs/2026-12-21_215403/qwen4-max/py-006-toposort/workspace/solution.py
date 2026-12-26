import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Return the lexicographically smallest topological ordering, or None if cyclic.

    Each edge (a, b) means a must come before b. Duplicate edges are ignored;
    a self-loop counts as a cycle.
    """
    all_nodes: set[str] = set()
    if nodes is not None:
        all_nodes.update(nodes)

    # Deduplicate edges so indegrees are not inflated by repeats.
    unique_edges: set[tuple[str, str]] = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        unique_edges.add((a, b))

    adj: dict[str, set[str]] = {n: set() for n in all_nodes}
    indegree: dict[str, int] = {n: 0 for n in all_nodes}

    for a, b in unique_edges:
        if b not in adj[a]:
            adj[a].add(b)
            indegree[b] += 1

    heap = [n for n in all_nodes if indegree[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for nxt in sorted(adj[node]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(all_nodes):
        return None
    return result
