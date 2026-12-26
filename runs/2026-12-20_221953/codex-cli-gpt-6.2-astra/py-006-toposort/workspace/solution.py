import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    indegree = dict.fromkeys(nodes or [], 0)
    successors: dict[str, set[str]] = {}

    for source, target in edges:
        indegree.setdefault(source, 0)
        neighbors = successors.setdefault(source, set())
        if target not in neighbors:
            neighbors.add(target)
            indegree[target] = indegree.get(target, 0) + 1

    ready = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    order = []

    while ready:
        node = heapq.heappop(ready)
        order.append(node)
        for target in successors.get(node, ()):
            indegree[target] -= 1
            if indegree[target] == 0:
                heapq.heappush(ready, target)

    return order if len(order) == len(indegree) else None
