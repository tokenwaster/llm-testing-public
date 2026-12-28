from collections import defaultdict
import heapq

def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    # adjacency list for outgoing edges and indegree counts
    adj = defaultdict(list)
    indeg = defaultdict(int)

    for a, b in edges:
        if a == b:
            return None  # self-loop => cycle
        adj[a].append(b)
        indeg[b] += 1

    # collect all nodes: those appearing in edges plus optional nodes
    all_nodes = set()
    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
    if nodes is not None:
        all_nodes.update(nodes)

    # Kahn's algorithm with min-heap (lexicographically smallest choice at each step)
    heap = [node for node in all_nodes if indeg.get(node, 0) == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        u = heapq.heappop(heap)
        result.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)

    # If not all nodes were processed, there is a cycle
    if len(result) != len(all_nodes):
        return None

    return result
