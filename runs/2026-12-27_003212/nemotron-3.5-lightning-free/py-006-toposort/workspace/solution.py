import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all nodes that must appear in the output
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    # If there are no nodes, return empty list
    if not all_nodes:
        return []

    # Deduplicate edges and check for self-loops
    unique_edges = set()
    for a, b in edges:
        if a == b:
            return None  # self-loop is a cycle
        unique_edges.add((a, b))

    # Build adjacency list and in-degree count
    adj = {node: [] for node in all_nodes}
    in_degree = {node: 0 for node in all_nodes}

    for a, b in unique_edges:
        adj[a].append(b)
        in_degree[b] += 1

    # Initialize min-heap with all nodes that have in-degree 0
    heap = []
    for node in all_nodes:
        if in_degree[node] == 0:
            heapq.heappush(heap, node)

    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    # If we processed all nodes, return the result; otherwise there's a cycle
    if len(result) == len(all_nodes):
        return result
    else:
        return None
