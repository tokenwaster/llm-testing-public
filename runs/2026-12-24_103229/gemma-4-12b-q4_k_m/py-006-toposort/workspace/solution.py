import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    """
    Performs a topological sort on a graph defined by edges (u, v) where u must come 
    before v. If multiple valid orderings exist, the lexicographically smallest one 
    is returned. If a cycle is detected, returns None.
    
    Args:
        edges: A list of (source, target) tuples.
        nodes: An optional list of additional nodes to include in the output.
        
    Returns:
        A list of strings representing the topological sort or None if a cycle exists.
    """
    # Collect all unique nodes from the edge list and the optional nodes list.
    all_nodes_set = set()
    for u, v in edges:
        all_nodes_set.add(u)
        all_nodes_set.add(v)
    if nodes:
        for n in nodes:
            all_nodes_set.add(n)

    # Build adjacency list and in-degree counts.
    # Using a set for edges ensures that duplicate (u, v) pairs are treated as a single constraint.
    # Using a set for adj[u] ensures we only iterate over unique targets.
    adj = {node: set() for node in all_nodes_set}
    in_degree = {node: 0 for node in all_nodes_set}
    
    unique_edges = set(edges)
    for u, v in unique_edges:
        adj[u].add(v)
        in_degree[v] += 1

    # Kahn's algorithm for topological sort.
    # A min-heap is used to ensure that we select the lexicographically smallest
    # available node at each step.
    heap = []
    for node in all_nodes_set:
        if in_degree[node] == 0:
            heapq.heappush(heap, node)
    
    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        
        # For each neighbor v of u, decrement its in-degree as u is now processed.
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                heapq.heappush(heap, v)

    # If the number of nodes in the result matches the number of unique nodes
    # identified, the graph is a DAG. Otherwise, a cycle was present.
    if len(result) == len(all_nodes_set):
        return result
    else:
        return None
