import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    """Return the lexicographically smallest topological order, or None on a cycle."""
    successors: dict[str, set[str]] = {}
    indegree: dict[str, int] = {}

    for n in nodes or []:
        successors.setdefault(n, set())
        indegree.setdefault(n, 0)

    for a, b in edges:
        for n in (a, b):
            successors.setdefault(n, set())
            indegree.setdefault(n, 0)
        if b not in successors[a]:
            successors[a].add(b)
            indegree[b] += 1

    heap = [n for n, d in indegree.items() if d == 0]
    heapq.heapify(heap)

    order: list[str] = []
    while heap:
        n = heapq.heappop(heap)
        order.append(n)
        for m in successors[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                heapq.heappush(heap, m)

    if len(order) != len(indegree):
        return None
    return order
