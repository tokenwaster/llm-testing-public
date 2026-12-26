import heapq


def topo_sort(
    edges: list[tuple[str, str]], nodes: list[str] | None = None
) -> list[str] | None:
    adjacency: dict[str, set[str]] = {}
    indegree: dict[str, int] = {}

    def add_node(node: str) -> None:
        if node not in indegree:
            indegree[node] = 0
            adjacency[node] = set()

    if nodes is not None:
        for node in nodes:
            add_node(node)

    for a, b in edges:
        add_node(a)
        add_node(b)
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

    if len(result) != len(indegree):
        return None

    return result
