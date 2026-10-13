from collections import defaultdict
import heapq


def topo_sort(edges, nodes=None):
    # Collect all distinct node identifiers that appear in `edges` and optionally those listed in `nodes`.
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)   # nodes argument may be an empty list as well

    # Detect a self‑loop early – it always creates a cycle.
    for a, b in edges:
        if a == b:
            return None

    indegree = defaultdict(int)
    adj = defaultdict(list)

    # Build the graph and compute incoming degree counts.
    for a, b in edges:
        adj[a].append(b)      # duplicate entries are fine – they represent real constraints
        indegree[b] += 1

    # Guarantee that every node has an entry in both dictionaries (even if it never appears as source).
    for n in all_nodes:
        if n not in adj:               # no outgoing edges → empty adjacency list.
            adj[n] = []
        indegree.setdefault(n, 0)      # ensure a zero indegree entry exists.

    # All nodes whose current indegree is zero are eligible for the next position.
    heap = [n for n in all_nodes if indegree.get(n) == 0]
    heapq.heapify(heap)

    order = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)
        for neighbor in adj[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    # If some node was never placed into the result list a cycle exists.
    if len(order) != len(all_nodes):
        return None

    return order
