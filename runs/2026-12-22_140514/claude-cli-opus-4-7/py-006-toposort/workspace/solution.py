import heapq


def topo_sort(edges, nodes=None):
    all_nodes = set()
    if nodes:
        all_nodes.update(nodes)
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)

    adj = {n: set() for n in all_nodes}
    indeg = {n: 0 for n in all_nodes}
    for a, b in edges:
        if a == b:
            return None
        if b not in adj[a]:
            adj[a].add(b)
            indeg[b] += 1

    heap = [n for n in all_nodes if indeg[n] == 0]
    heapq.heapify(heap)
    result = []
    while heap:
        n = heapq.heappop(heap)
        result.append(n)
        for m in adj[n]:
            indeg[m] -= 1
            if indeg[m] == 0:
                heapq.heappush(heap, m)

    if len(result) != len(all_nodes):
        return None
    return result
