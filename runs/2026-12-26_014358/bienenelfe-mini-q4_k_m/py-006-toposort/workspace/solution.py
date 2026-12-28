import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    edge_set = set(edges)
    all_nodes = set()
    for a, b in edge_set:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)
    
    graph = {node: [] for node in all_nodes}
    indegree = {node: 0 for node in all_nodes}
    
    for a, b in edge_set:
        if a == b:
            return None
        graph[a].append(b)
        indegree[b] += 1
    
    heap = [node for node in all_nodes if indegree[node] == 0]
    heapq.heapify(heap)
    
    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in graph[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)
    
    if len(result) != len(all_nodes):
        return None
    return result
