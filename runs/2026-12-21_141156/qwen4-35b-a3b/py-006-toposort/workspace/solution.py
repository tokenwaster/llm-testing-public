"""Lexicographically smallest topological ordering via Kahn's algorithm + min-heap."""

from __future__ import annotations

import heapq
from typing import Dict, List, Optional, Set, Tuple

__all__ = ["topo_sort"]


def topo_sort(
    edges: list[tuple[str, str]],
    nodes: list[str] | None = None,
) -> list[str] | None:
    """Return a topological ordering of all nodes, or ``None`` if there is a cycle.

    Each edge ``(a, b)`` means ``a`` must come before ``b``.  When multiple valid
    orderings exist, the lexicographically smallest one is returned (Kahn's
    algorithm with a min-heap: at each step pick the alphabetically first node
    whose predecessors have all been emitted).

    ``nodes`` may list extra nodes that take part in no edge; every node that
    appears in ``edges`` is always part of the output as well.

    Duplicate edges are collapsed, and a self-loop ``(x, x)`` is treated as a
    cycle (so ``None`` is returned).
    """
    adjacency: Dict[str, Set[str]] = {}
    indegree: Dict[str, int] = {}
    all_nodes: Set[str] = set()

    # Nodes explicitly supplied (even if they have no edges).
    if nodes is not None:
        for node in nodes:
            all_nodes.add(node)
            adjacency.setdefault(node, set())
            indegree.setdefault(node, 0)

    seen_edges: Set[Tuple[str, str]] = set()
    for edge in edges:
        a, b = edge
        all_nodes.add(a)
        all_nodes.add(b)

        # A self-loop makes a valid ordering impossible.
        if a == b:
            return None

        # Collapse duplicate edges so indegrees are not inflated.
        if (a, b) in seen_edges:
            continue
        seen_edges.add((a, b))

        adjacency.setdefault(a, set()).add(b)
        indegree.setdefault(a, 0)
        indegree.setdefault(b, 0)
        indegree[b] += 1

    # Seed the heap with every currently available node.
    heap: List[str] = [node for node, degree in indegree.items() if degree == 0]
    heapq.heapify(heap)

    order: List[str] = []
    while heap:
        current = heapq.heappop(heap)
        order.append(current)
        for successor in adjacency.get(current, ()):  # already a set: no duplicates
            indegree[successor] -= 1
            if indegree[successor] == 0:
                heapq.heappush(heap, successor)

    # Some nodes never became available -> the graph has a cycle.
    if len(order) != len(all_nodes):
        return None

    return order


if __name__ == "__main__":  # pragma: no cover - manual sanity checks
    assert topo_sort([("b", "c"), ("a", "c")]) == ["a", "b", "c"]
    assert topo_sort([("b", "a")]) == ["b", "a"]
    assert topo_sort([], ["b", "a", "c"]) == ["a", "b", "c"]
    assert topo_sort([("a", "b")], ["c"]) == ["a", "b", "c"]
    assert topo_sort([("a", "b"), ("a", "b")], ["a", "b"]) == ["a", "b"]
    assert topo_sort([("a", "b"), ("b", "a")]) is None
    assert topo_sort([("x", "x")]) is None
    assert topo_sort([("c", "a"), ("a", "b"), ("b", "d"), ("c", "e")]) == [
        "c",
        "a",
        "b",
        "d",
        "e",
    ]
