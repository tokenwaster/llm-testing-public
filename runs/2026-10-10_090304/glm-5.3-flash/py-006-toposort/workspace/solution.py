import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    graph: dict[str, set[str]] = defaultdict(set)
    indegree: dict[str, int] = defaultdict(int)

    all_nodes: set[str] = set(nodes) if nodes else set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    for a, b in edges:
        if b not in graph[a]:
            graph[a].add(b)
            indegree[b] += 1

    heap = [n for n in all_nodes if indegree[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        current = heapq.heappop(heap)
        result.append(current)
        for neighbor in graph[current]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
