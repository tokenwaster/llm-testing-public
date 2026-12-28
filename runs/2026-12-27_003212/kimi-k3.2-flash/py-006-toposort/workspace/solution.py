import heapq


def topo_sort(
    edges: list[tuple[str, str]],
    nodes: list[str] | None = None,
) -> list[str] | None:
    all_nodes = set(nodes) if nodes is not None else set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    adjacency: dict[str, set[str]] = {node: set() for node in all_nodes}
    indegree: dict[str, int] = {node: 0 for node in all_nodes}

    for a, b in edges:
        if b not in adjacency[a]:
            adjacency[a].add(b)
            indegree[b] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(available)

    result: list[str] = []
    while available:
        node = heapq.heappop(available)
        result.append(node)

        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(available, neighbor)

    return result if len(result) == len(all_nodes) else None
