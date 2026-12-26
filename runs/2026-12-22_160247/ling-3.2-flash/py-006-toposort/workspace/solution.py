import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Topological sort with lexicographically smallest ordering (Kahn + min-heap).

    Returns None if the graph contains a cycle.
    """
    # Collect all nodes: those appearing in edges plus any extra given nodes.
    node_set: set[str] = set()
    for a, b in edges:
        node_set.add(a)
        node_set.add(b)
    if nodes:
        node_set.update(nodes)

    # Build adjacency sets (dedupe duplicate edges) and indegrees.
    adj: dict[str, set[str]] = {n: set() for n in node_set}
    indeg: dict[str, int] = {n: 0 for n in node_set}
    for a, b in edges:
        if b not in adj[a]:
            adj[a].add(b)
            indeg[b] += 1

    # Min-heap of currently available (indegree 0) nodes.
    heap = [n for n in node_set if indeg[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)

    # If not all nodes were placed, a cycle exists (self-loops included).
    if len(result) != len(node_set):
        return None
    return result
