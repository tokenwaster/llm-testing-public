import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    if nodes is None:
        nodes = []

    all_nodes = set(nodes)
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    adj = {node: set() for node in all_nodes}
    indegree = {node: 0 for node in all_nodes}

    seen = set()
    for a, b in edges:
        if a == b:
            return None
        if (a, b) in seen:
            continue
        seen.add((a, b))
        adj[a].add(b)
        indegree[b] += 1

    heap = []
    for node in all_nodes:
        if indegree[node] == 0:
            heapq.heappush(heap, node)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None

    return result
