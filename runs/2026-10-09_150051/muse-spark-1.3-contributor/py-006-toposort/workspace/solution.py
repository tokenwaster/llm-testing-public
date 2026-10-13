import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set()
    if nodes is not None:
        for n in nodes:
            all_nodes.add(n)
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    adj: dict[str, set[str]] = {n: set() for n in all_nodes}
    indegree: dict[str, int] = {n: 0 for n in all_nodes}

    unique_edges = set(edges)
    for a, b in unique_edges:
        if b not in adj[a]:
            adj[a].add(b)
            indegree[b] += 1

    heap: list[str] = [n for n, d in indegree.items() if d == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                heapq.heappush(heap, v)

    if len(result) != len(all_nodes):
        return None
    return result
