from heapq import heapify, heappop, heappush


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    indegree = dict.fromkeys(nodes if nodes is not None else (), 0)
    successors: dict[str, set[str]] = {}

    for a, b in edges:
        indegree.setdefault(a, 0)
        indegree.setdefault(b, 0)
        neighbors = successors.setdefault(a, set())
        if b not in neighbors:
            neighbors.add(b)
            indegree[b] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapify(available)
    order: list[str] = []

    while available:
        node = heappop(available)
        order.append(node)
        for neighbor in successors.get(node, ()):
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heappush(available, neighbor)

    return order if len(order) == len(indegree) else None
