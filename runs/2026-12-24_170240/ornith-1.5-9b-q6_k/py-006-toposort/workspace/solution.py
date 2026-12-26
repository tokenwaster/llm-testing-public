import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    if nodes is None:
        nodes = []

    # Collect all nodes: those from edges plus any explicitly provided nodes.
    all_nodes = set(nodes)
    edge_set = set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        edge_set.add((a, b))

    # Build adjacency list and in-degree counts.
    # Using a set for edges and adjacency prevents duplicate edges from
    # inflating in-degrees (which would cause false cycle detection).
    adj: dict[str, set[str]] = defaultdict(set)
    in_degree = {n: 0 for n in all_nodes}

    for a, b in edge_set:
        adj[a].add(b)
        in_degree[b] += 1

    # Kahn's algorithm with a min-heap to get the lexicographically smallest
    # topological ordering.
    heap = [n for n in all_nodes if in_degree[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    # If not all nodes were output, the graph contains a cycle.
    if len(result) != len(all_nodes):
        return None

    return result
