import heapq
from collections import defaultdict

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # Collect all distinct nodes from edges and optional node list
    node_set = set()
    for a, b in edges:
        node_set.add(a)
        node_set.add(b)
    
    if nodes is not None:
        if nodes:  # non-empty list
            node_set.update(nodes)
    
    # Build adjacency list (defaultdict) and indegree counts
    graph = defaultdict(list)
    indeg = {node: 0 for node in node_set}
    
    for a, b in edges:
        if a == b:
            return None
        graph[a].append(b)
        indeg[b] += 1
    
    # Initialize heap with nodes having zero indegree
    heap = [node for node in node_set if indeg[node] == 0]
    heapq.heapify(heap)
    
    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in graph[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    
    # If not all nodes were processed, the graph contains a cycle
    if len(result) != len(node_set):
        return None
    else:
        return result
