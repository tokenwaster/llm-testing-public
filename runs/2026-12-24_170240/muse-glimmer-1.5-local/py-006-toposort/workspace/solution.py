import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    node_set: set[str] = set(nodes) if nodes else set()

    for a, b in edges:
        node_set.add(a)
        node_set.add(b)

    adjacency: dict[str, set[str]] = {node: set() for node in node_set}
    indegree: dict[str, int] = {node: 0 for node in node_set}

    for a, b in edges:
        if b not in adjacency[a]:
            adjacency[a].add(b)
            indegree[b] += 1

    heap = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(heap)

    result: list[str] = []

    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(node_set):
        return None

    return result
