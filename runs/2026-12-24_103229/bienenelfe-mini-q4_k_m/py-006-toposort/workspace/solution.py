import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes = set()
    if nodes is not None:
        all_nodes.update(nodes)
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    
    graph = {node: set() for node in all_nodes}
    indegree = {node: 0 for node in all_nodes}
    seen_edges = set()
    
    for a, b in edges:
        if a == b:
            return None
        if (a, b) in seen_edges:
            continue
        seen_edges.add((a, b))
        graph[a].add(b)
        indegree[b] += 1
    
    heap = [node for node in all_nodes if indegree[node] == 0]
    heapq.heapify(heap)
    order = []
    
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in graph[u]:
            indegree[v] -= 1
            if indegree[v] == 0:
                heapq.heappush(heap, v)
    
    if len(order) != len(all_nodes):
        return None
    return order
