import heapq


def topo_sort(edges, nodes=None):
    """Return the lexicographically smallest topological ordering, or None on a cycle.

    edges: list of (a, b) pairs meaning a must come before b.
    nodes: optional extra nodes to include even if they have no edges.
    """
    successors = {}
    indegree = {}

    def add_node(n):
        if n not in indegree:
            indegree[n] = 0
            successors[n] = set()

    if nodes:
        for n in nodes:
            add_node(n)

    for a, b in edges:
        add_node(a)
        add_node(b)
        if a == b:
            # Self-loop is a cycle.
            return None
        if b not in successors[a]:
            successors[a].add(b)
            indegree[b] += 1

    heap = [n for n, d in indegree.items() if d == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        n = heapq.heappop(heap)
        order.append(n)
        for m in successors[n]:
            indegree[m] -= 1
            if indegree[m] == 0:
                heapq.heappush(heap, m)

    if len(order) != len(indegree):
        return None
    return order
