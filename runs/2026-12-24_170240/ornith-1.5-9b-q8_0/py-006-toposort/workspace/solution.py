import heapq
from collections import defaultdict


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    node_set = set()
    edge_set = set()
    for a, b in edges:
        node_set.add(a)
        node_set.add(b)
        edge_set.add((a, b))
    if nodes is not None:
        node_set.update(nodes)

    adj = defaultdict(list)
    in_degree = {n: 0 for n in node_set}

    for a, b in edge_set:
        adj[a].append(b)
        in_degree[b] += 1

    heap = [n for n in node_set if in_degree[n] == 0]
    heapq.heapify(heap)

    result = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(node_set):
        return None

    return result
