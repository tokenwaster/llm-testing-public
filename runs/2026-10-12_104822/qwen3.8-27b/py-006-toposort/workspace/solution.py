import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes is not None else set()
    adj: dict[str, set[str]] = {}

    for node in all_nodes:
        adj.setdefault(node, set())

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set())

    indegree: dict[str, int] = {node: 0 for node in all_nodes}
    for a in all_nodes:
        for b in adj[a]:
            indegree[b] += 1

    heap = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(heap)

    order: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        order.append(node)

        for neighbor in adj[node]:
            indegree[neighbor] -= 1
            if indegree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    return order if len(order) == len(all_nodes) else None
