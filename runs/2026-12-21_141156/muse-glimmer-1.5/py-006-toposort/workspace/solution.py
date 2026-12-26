import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes else set()

    adjacency: dict[str, list[str]] = {}
    indegree: dict[str, int] = {}

    def ensure(node: str) -> None:
        if node not in all_nodes:
            all_nodes.add(node)
        if node not in adjacency:
            adjacency[node] = []
        if node not in indegree:
            indegree[node] = 0

    for a, b in edges:
        ensure(a)
        ensure(b)

    seen_edges: set[tuple[str, str]] = set()
    for a, b in edges:
        if (a, b) in seen_edges:
            continue
        seen_edges.add((a, b))
        adjacency[a].append(b)
        indegree[b] += 1

    heap: list[str] = [node for node, deg in indegree.items() if deg == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adjacency.get(node, []):
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None
    return result
