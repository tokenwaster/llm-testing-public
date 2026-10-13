from heapq import heappop, heappush


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    adjacency: dict[str, set[str]] = {}
    indegree: dict[str, int] = {}

    def add_node(node: str) -> None:
        if node not in indegree:
            indegree[node] = 0
            adjacency[node] = set()

    for node in nodes or []:
        add_node(node)

    for a, b in edges:
        add_node(a)
        add_node(b)
        if b not in adjacency[a]:
            adjacency[a].add(b)
            indegree[b] += 1

    available = [node for node, degree in indegree.items() if degree == 0]
    import heapq
    heapq.heapify(available)

    ordering = []
    while available:
        node = heappop(available)
        ordering.append(node)
        for neighbor in adjacency[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heappush(available, neighbor)

    return ordering if len(ordering) == len(indegree) else None
