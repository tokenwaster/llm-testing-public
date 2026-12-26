import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    successors: dict[str, set[str]] = {node: set() for node in (nodes or [])}
    for a, b in edges:
        successors.setdefault(a, set()).add(b)
        successors.setdefault(b, set())

    indegree = dict.fromkeys(successors, 0)
    for targets in successors.values():
        for target in targets:
            indegree[target] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(available)

    order: list[str] = []
    while available:
        node = heapq.heappop(available)
        order.append(node)
        for target in successors[node]:
            indegree[target] -= 1
            if indegree[target] == 0:
                heapq.heappush(available, target)

    return order if len(order) == len(successors) else None
