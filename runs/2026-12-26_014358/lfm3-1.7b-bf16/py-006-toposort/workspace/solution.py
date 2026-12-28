from collections import defaultdict
import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    adj = defaultdict(list)
    indeg = defaultdict(int)

    all_nodes = set()

    for a, b in edges:
        if a == b:
            return None  # self-loop => cycle
        adj[a].append(b)
        indeg[b] += 1
        all_nodes.add(a)
        all_nodes.add(b)

    if nodes is not None:
        for n in nodes:
            all_nodes.add(n)

    # Ensure every node has an entry in indeg dict with default 0
    for node in all_nodes:
        if node not in indeg:
            indeg[node] = 0

    heap = [node for node in all_nodes if indeg[node] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj.get(u, []):
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)

    if len(result) != len(all_nodes):
        return None

    return result
