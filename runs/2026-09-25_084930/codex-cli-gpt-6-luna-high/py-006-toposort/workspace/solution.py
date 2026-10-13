import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    all_nodes = set(nodes or [])
    adjacency: dict[str, set[str]] = {}

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        adjacency.setdefault(a, set()).add(b)
        adjacency.setdefault(b, set())

    for node in all_nodes:
        adjacency.setdefault(node, set())

    indegree = {node: 0 for node in all_nodes}
    for neighbors in adjacency.values():
        for neighbor in neighbors:
            indegree[neighbor] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(available)

    ordering = []
    while available:
        node = heapq.heappop(available)
        ordering.append(node)
        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(available, neighbor)

    return ordering if len(ordering) == len(all_nodes) else None
