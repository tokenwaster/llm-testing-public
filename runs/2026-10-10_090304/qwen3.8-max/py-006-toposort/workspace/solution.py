import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set()
    adjacency: dict[str, set[str]] = {}

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        adjacency.setdefault(a, set()).add(b)

    if nodes is not None:
        for node in nodes:
            all_nodes.add(node)

    indegree = {node: 0 for node in all_nodes}

    for targets in adjacency.values():
        for target in targets:
            indegree[target] += 1

    heap = [node for node in all_nodes if indegree[node] == 0]
    heapq.heapify(heap)

    result = []

    while heap:
        node = heapq.heappop(heap)
        result.append(node)

        for neighbor in adjacency.get(node, ()):
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
