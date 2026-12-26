import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """
    Performs a topological sort on a directed graph represented by a list of edges
    (a, b) where a must come before b. Returns the lexicographically smallest
    topological order or None if a cycle is detected.
    """
    adj = {}
    in_degree = {}
    all_nodes = set()

    # Collect all nodes mentioned in the nodes list
    if nodes:
        all_nodes.update(nodes)

    # Collect all nodes mentioned in the edges
    for u, v in edges:
        all_nodes.add(u)
        all_nodes.add(v)

    # Initialize data structures for all unique nodes
    for node in all_nodes:
        adj[node] = []
        in_degree[node] = 0

    # Build the adjacency list and calculate in-degrees
    # Duplicate edges are handled naturally by incrementing in-degree multiple times
    for u, v in edges:
        adj[u].append(v)
        in_degree[v] += 1

    # Kahn's algorithm with a min-heap to ensure lexicographical order
    # Nodes with in-degree 0 are the starting candidates
    heap = [node for node in all_nodes if in_degree[node] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        # Always pick the alphabetically smallest node among those with in-degree 0
        u = heapq.heappop(heap)
        result.append(u)
        
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    # If result contains all nodes, no cycle exists
    if len(result) == len(all_nodes):
        return result
    else:
        # Cycle detected
        return None
