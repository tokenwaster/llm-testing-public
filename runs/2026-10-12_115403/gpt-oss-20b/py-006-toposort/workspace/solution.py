#!/usr/bin/env python3
"""
Topological sort with lexicographically smallest ordering.
"""

import heapq
from collections import defaultdict
from typing import List, Tuple, Optional


def topo_sort(
    edges: List[Tuple[str, str]],
    nodes: Optional[List[str]] = None,
) -> Optional[List[str]]:
    """
    Return a topological ordering of all nodes in the graph defined by `edges`.
    If several orderings are possible, return the lexicographically smallest one.
    If the graph contains a cycle (including self‑loops), return None.

    Parameters
    ----------
    edges : List[Tuple[str, str]]
        Each tuple (a, b) means node a must come before node b.
    nodes : Optional[List[str]], default None
        Additional nodes to include in the output even if they have no edges.
        Nodes that appear in `edges` are always included.

    Returns
    -------
    Optional[List[str]]
        The lexicographically smallest topological ordering, or None if a cycle exists.
    """
    # Collect all nodes
    node_set = set()
    for a, b in edges:
        node_set.add(a)
        node_set.add(b)
    if nodes:
        node_set.update(nodes)

    # Build adjacency list and indegree counts using deduped edges
    adj: defaultdict[str, List[str]] = defaultdict(list)
    indeg: dict[str, int] = {node: 0 for node in node_set}
    seen_edges = set()

    for a, b in edges:
        if a == b:
            # Self-loop is a cycle
            return None
        if (a, b) in seen_edges:
            continue
        seen_edges.add((a, b))
        adj[a].append(b)
        indeg[b] += 1

    # Min-heap of nodes with zero indegree
    heap = [node for node in indeg if indeg[node] == 0]
    heapq.heapify(heap)

    order: List[str] = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)

    # If all nodes are processed, return the order; otherwise cycle exists
    return order if len(order) == len(node_set) else None


# Example usage (uncomment to test)
if __name__ == "__main__":
    print(topo_sort([("b", "c"), ("a", "c")]))  # ['a', 'b', 'c']
