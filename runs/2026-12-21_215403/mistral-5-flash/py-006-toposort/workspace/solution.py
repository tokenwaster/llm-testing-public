import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    all_nodes = set(nodes) if nodes is not None else set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    adjacency = {node: [] for node in all_nodes}
    indegree = {node: 0 for node in all_nodes}

    for a, b in edges:
        adjacency[a].append(b)
        indegree[b] += 1

    heap = [node for node in all_nodes if indegree[node] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)

        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
