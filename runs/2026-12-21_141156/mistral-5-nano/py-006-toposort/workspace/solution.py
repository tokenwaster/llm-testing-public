import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    node_set = set(nodes) if nodes is not None else set()

    for a, b in edges:
        node_set.add(a)
        node_set.add(b)

    adjacency = {node: set() for node in node_set}
    indegree = {node: 0 for node in node_set}

    for a, b in edges:
        if b not in adjacency[a]:
            adjacency[a].add(b)
            indegree[b] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(available)
    result = []

    while available:
        node = heapq.heappop(available)
        result.append(node)

        for successor in adjacency[node]:
            indegree[successor] -= 1
            if indegree[successor] == 0:
                heapq.heappush(available, successor)

    if len(result) != len(node_set):
        return None

    return result
