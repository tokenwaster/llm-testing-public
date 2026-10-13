import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Return the lexicographically smallest topological ordering of the graph,
    or None if the graph contains a cycle.

    edges: list of (a, b) pairs meaning "a must come before b".
    nodes: optional additional nodes to include even if they have no edges.
    """
    # Dedupe edges (duplicates don't change reachability or ordering).
    edge_set = set(edges)

    # Collect all nodes: those mentioned in edges plus any extra nodes.
    node_set = set()
    for a, b in edge_set:
        node_set.add(a)
        node_set.add(b)
    if nodes is not None:
        node_set.update(nodes)

    # Build adjacency list and in-degree table.
    adj: dict[str, list[str]] = {n: [] for n in node_set}
    indeg: dict[str, int] = {n: 0 for n in node_set}
    for a, b in edge_set:
        adj[a].append(b)
        indeg[b] += 1
        # A self-loop is a cycle: the node's in-degree can never reach 0,
        # so it will never enter the heap and the final length check fails.

    # Kahn's algorithm with a min-heap for lexicographically smallest order.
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

    # If we couldn't emit every node, there was a cycle.
    if len(result) != len(node_set):
        return None
    return result
