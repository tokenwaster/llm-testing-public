def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    import heapq
    from collections import defaultdict

    # Collect all distinct nodes appearing in edges or provided via `nodes`
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    # Build adjacency list and indegree counts
    adj = defaultdict(list)          # source -> list of targets (including duplicates)
    indeg = {node: 0 for node in all_nodes}

    for a, b in edges:
        if a == b:                  # self-loop => cycle
            return None
        adj[a].append(b)
        indeg[b] += 1

    # Initialize heap with nodes that have zero indegree
    heap = []
    for node in all_nodes:
        if indeg[node] == 0:
            heapq.heappush(heap, node)

    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)

    # If not all nodes were processed, the graph contains a cycle
    if len(result) != len(all_nodes):
        return None
    else:
        return result
