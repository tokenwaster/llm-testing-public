import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all nodes from edges and optional nodes list
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    # Check for self-loops and deduplicate edges
    unique_edges = set()
    for a, b in edges:
        if a == b:
            return None  # self-loop is a cycle
        unique_edges.add((a, b))

    # Build adjacency list and in-degree count
    adj = {n: [] for n in all_nodes}
    in_degree = {n: 0 for n in all_nodes}
    for a, b in unique_edges:
        adj[a].append(b)
        in_degree[b] += 1

    # Kahn's algorithm with min-heap for lexicographically smallest order
    heap = []
    for n in all_nodes:
        if in_degree[n] == 0:
            heapq.heappush(heap, n)

    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    # If not all nodes are in result, there is a cycle
    if len(result) != len(all_nodes):
        return None

    return result
