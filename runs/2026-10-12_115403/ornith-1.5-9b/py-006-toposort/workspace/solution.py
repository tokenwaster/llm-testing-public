import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all nodes: those appearing in edges plus any extra nodes given.
    all_nodes = set(nodes) if nodes is not None else set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    # Deduplicate edges; a self-loop is a cycle.
    edge_set = set(edges)
    for a, b in edge_set:
        if a == b:
            return None

    # Build adjacency list and in-degree counts.
    adj: dict[str, set] = defaultdict(set)
    in_degree = {node: 0 for node in all_nodes}
    for a, b in edge_set:
        adj[a].add(b)
        in_degree[b] += 1

    # Start Kahn's algorithm with all zero in-degree nodes in a min-heap.
    heap = [node for node in all_nodes if in_degree[node] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    # If not every node was emitted, a cycle exists.
    if len(result) != len(all_nodes):
        return None

    return result
