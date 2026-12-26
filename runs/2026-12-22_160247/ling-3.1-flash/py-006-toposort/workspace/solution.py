import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Return the lexicographically smallest topological ordering of the graph.

    `edges` is a list of (a, b) pairs meaning a must come before b.
    `nodes`, if given, adds extra nodes that must appear in the output even
    if they have no edges. Returns None if the graph contains a cycle
    (including self-loops).
    """
    all_nodes: set[str] = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes:
        all_nodes.update(nodes)

    adj: dict[str, set[str]] = {n: set() for n in all_nodes}
    indegree: dict[str, int] = {n: 0 for n in all_nodes}

    # Deduplicate edges so repeated edges don't inflate indegrees.
    for a, b in edges:
        if b not in adj[a]:
            adj[a].add(b)
            indegree[b] += 1

    heap = [n for n in all_nodes if indegree[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for nxt in adj[node]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                heapq.heappush(heap, nxt)

    if len(result) != len(all_nodes):
        return None
    return result
