from heapq import heapify, heappop, heappush


def topo_sort(
    edges: list[tuple[str, str]],
    nodes: list[str] | None = None,
) -> list[str] | None:
    all_nodes = set(nodes or [])
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    graph = {node: [] for node in all_nodes}
    indegree = {node: 0 for node in all_nodes}

    for a, b in edges:
        graph[a].append(b)
        indegree[b] += 1

    heap = [node for node in all_nodes if indegree[node] == 0]
    heapify(heap)

    result = []

    while heap:
        node = heappop(heap)
        result.append(node)

        for neighbor in graph[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
