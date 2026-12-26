import heapq


def topo_sort(edges, nodes=None):
    """Return the lexicographically smallest topological ordering of the graph,
    or None if the graph contains a cycle.

    edges: list of (a, b) pairs meaning a must come before b.
    nodes: optional list of extra nodes to include.
    """
    adj = {}
    indeg = {}

    def add_node(n):
        if n not in adj:
            adj[n] = set()
            indeg[n] = 0

    if nodes is not None:
        for n in nodes:
            add_node(n)

    for a, b in edges:
        add_node(a)
        add_node(b)
        if a == b:
            # Self-loop is a cycle.
            return None
        if b not in adj[a]:
            adj[a].add(b)
            indeg[b] += 1

    heap = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)

    if len(result) != len(adj):
        return None
    return result
