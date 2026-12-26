import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)
    
    indegree = {node: 0 for node in all_nodes}
    adj = {node: set() for node in all_nodes}
    unique_edges = set(edges)
    for a, b in unique_edges:
        adj[a].add(b)
        indegree[b] += 1
    
    heap = [node for node in all_nodes if indegree[node] == 0]
    heapq.heapify(heap)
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
