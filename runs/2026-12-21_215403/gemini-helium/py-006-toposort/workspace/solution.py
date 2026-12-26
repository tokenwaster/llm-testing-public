import heapq


def topo_sort(
    edges: list[tuple[str, str]],
    nodes: list[str] | None = None,
) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes is not None else set()
    adj: dict[str, set[str]] = {}
    indegree: dict[str, int] = {}

    for u, v in edges:
        if u == v:
            return None
        all_nodes.add(u)
        all_nodes.add(v)
        neighbors = adj.setdefault(u, set())
        if v not in neighbors:
            neighbors.add(v)
            indegree[v] = indegree.get(v, 0) + 1

    heap: list[str] = [n for n in all_nodes if indegree.get(n, 0) == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj.get(node, ()):
            new_deg = indegree[neighbor] - 1
            indegree[neighbor] = new_deg
            if new_deg == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None
    return result
