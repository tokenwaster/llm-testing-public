import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Build adjacency list and in-degree count with deduplication
    graph = defaultdict(set)
    in_degree = defaultdict(int)

    # Collect all nodes from edges
    all_nodes = set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        if a == b:
            return None  # Self-loop is a cycle
        graph[a].add(b)
        in_degree[b] += 1

    # Add optional nodes that may not appear in edges
    if nodes:
        for n in nodes:
            all_nodes.add(n)

    # Initialize in-degrees for nodes that never appear as a destination
    for n in all_nodes:
        if n not in in_degree:
            in_degree[n] = 0

    # Kahn's algorithm with min-heap for lexicographically smallest ordering
    heap = []
    for n in all_nodes:
        if in_degree[n] == 0:
            heap.append(n)
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None  # Cycle detected

    return result
