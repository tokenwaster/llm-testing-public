from heapq import heapify, heappop, heappush


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    all_nodes = set(nodes or ())
    adjacency: dict[str, set[str]] = {}
    indegree: dict[str, int] = {}

    for source, target in edges:
        all_nodes.add(source)
        all_nodes.add(target)
        adjacency.setdefault(source, set())
        adjacency.setdefault(target, set())
        indegree.setdefault(source, 0)
        indegree.setdefault(target, 0)

    for source, target in edges:
        if target not in adjacency[source]:
            adjacency[source].add(target)
            indegree[target] += 1

    available = [node for node in all_nodes if indegree[node] == 0]
    heapify(available)
    ordering: list[str] = []

    while available:
        node = heappop(available)
        ordering.append(node)

        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heappush(available, neighbor)

    if len(ordering) != len(all_nodes):
        return None

    return ordering
