import heapq


def topo_sort(edges: list[tuple[str, str]], nodes: list[str] | None = None) -> list[str] | None:
    all_nodes: set[str] = set(nodes) if nodes else set()
    unique_edges: set[tuple[str, str]] = set()

    for a, b in edges:
        all_nodes.add(a)
        all_nodes.add(b)
        unique_edges.add((a, b))

    adjacency: dict[str, list[str]] = {n: [] for n in all_nodes}
    in_degree: dict[str, int] = {n: 0 for n in all_nodes}

    for a, b in unique_edges:
        adjacency[a].append(b)
        in_degree[b] += 1

    heap = [n for n in all_nodes if in_degree[n] == 0]
    heapq.heapify(heap)

    result: list[str] = []
    while heap:
        node = heapq.heappop(heap)
        result.append(node)
        for neighbor in adjacency[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                heapq.heappush(heap, neighbor)

    if len(result) != len(all_nodes):
        return None
    return result
