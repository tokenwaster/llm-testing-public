import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes = set(nodes or [])
    adj: dict[str, set[str]] = {}
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        adj.setdefault(a, set()).add(b)

    indeg = {n: 0 for n in all_nodes}
    for a, targets in adj.items():
        for b in targets:
            indeg[b] += 1

    heap = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(heap)
    result: list[str] = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in adj.get(n, ()):
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)

    return result if len(result) == len(all_nodes) else None
