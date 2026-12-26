from heapq import heapify, heappop, heappush


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    indegree = dict.fromkeys(nodes or [], 0)
    successors: dict[str, set[str]] = {}

    for before, after in edges:
        indegree.setdefault(before, 0)
        indegree.setdefault(after, 0)
        neighbors = successors.setdefault(before, set())
        if after not in neighbors:
            neighbors.add(after)
            indegree[after] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapify(available)
    ordering = []

    while available:
        node = heappop(available)
        ordering.append(node)
        for neighbor in successors.get(node, ()):
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heappush(available, neighbor)

    return ordering if len(ordering) == len(indegree) else None
