import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    successors: dict[str, set[str]] = {}
    for node in nodes or []:
        successors.setdefault(node, set())
    for a, b in edges:
        successors.setdefault(a, set()).add(b)
        successors.setdefault(b, set())

    indegree = {node: 0 for node in successors}
    for targets in successors.values():
        for target in targets:
            indegree[target] += 1

    heap = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(heap)
    order: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for target in successors[node]:
            indegree[target] -= 1
            if indegree[target] == 0:
                heapq.heappush(heap, target)

    return order if len(order) == len(successors) else None
