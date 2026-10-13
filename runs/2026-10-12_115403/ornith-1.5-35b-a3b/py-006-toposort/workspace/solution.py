import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    adj: dict[str, list[str]] = {}
    in_degree: dict[str, int] = {}

    def ensure(node: str) -> None:
        if node not in adj:
            adj[node] = []
            in_degree[node] = 0

    seen_edges: set[tuple[str, str]] = set()
    for a, b in edges:
        ensure(a)
        ensure(b)
        edge = (a, b)
        if edge not in seen_edges:
            seen_edges.add(edge)
            adj[a].append(b)
            in_degree[b] += 1

    if nodes is not None:
        for node in nodes:
            ensure(node)

    heap = [node for node in in_degree if in_degree[node] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for succ in adj[node]:
            in_degree[succ] -= 1
            if in_degree[succ] == 0:
                heapq.heappush(heap, succ)

    if len(result) != len(in_degree):
        return None

    return result
