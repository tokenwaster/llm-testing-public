import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """Lexicographically smallest topological order (Kahn + min-heap), or None if cyclic."""
    graph: dict[str, set[str]] = defaultdict(set)
    indegree: dict[str, int] = defaultdict(int)
    all_nodes: set[str] = set(nodes) if nodes else set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        if a == b:
            return None
        if b not in graph[a]:
            graph[a].add(b)
            indegree[b] += 1

    for n in all_nodes:
        indegree.setdefault(n, 0)

    heap = [n for n in all_nodes if indegree[n] == 0]
    heapq.heapify(heap)

    order: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for nei in graph[node]:
            indegree[nei] -= 1
            if indegree[nei] == 0:
                heapq.heappush(heap, nei)

    if len(order) != len(all_nodes):
        return None
    return order
