"""
Minimum Spanning Tree service layer.

Provides Prim's and Kruskal's algorithms with execution timing,
total weight, structured edge list, validation, and comparison.
No new MST algorithms beyond these two.
"""

import heapq
import time
from dataclasses import dataclass, field
from typing import Any

# ---------------------------------------------------------------------------
# Prim's algorithm (unchanged logic from original)
# ---------------------------------------------------------------------------


def _prims_algorithm(graph: dict[str, list[tuple[str, int | float]]], start: str) -> tuple[list[tuple[str, str, int | float]], int | float]:
    """
    Prim's MST algorithm. Returns (mst_edges, total_cost).
    """
    visited: set[str] = set()
    min_heap: list[tuple[int | float, str, str | None]] = [(0, start, None)]
    mst: list[tuple[str, str, int | float]] = []
    total_cost: int | float = 0

    while min_heap:
        cost, u, parent = heapq.heappop(min_heap)
        if u in visited:
            continue
        visited.add(u)
        total_cost += cost
        if parent is not None:
            mst.append((parent, u, cost))
        for v, w in graph[u]:
            if v not in visited:
                heapq.heappush(min_heap, (w, v, u))

    return mst, total_cost


# ---------------------------------------------------------------------------
# Kruskal's algorithm (unchanged logic from original)
# ---------------------------------------------------------------------------


def _kruskal_algorithm(
    edges: list[tuple[str, str, int | float]],
    vertices: list[str],
) -> tuple[list[tuple[str, str, int | float]], int | float]:
    """
    Kruskal's MST algorithm. Returns (mst_edges, total_cost).
    """
    parent: dict[str, str] = {v: v for v in vertices}

    def find(v: str) -> str:
        if parent[v] != v:
            parent[v] = find(parent[v])
        return parent[v]

    def union(a: str, b: str) -> None:
        parent[find(a)] = find(b)

    mst: list[tuple[str, str, int | float]] = []
    total_cost: int | float = 0
    edges_sorted = sorted(edges, key=lambda x: x[2])

    for u, v, w in edges_sorted:
        if find(u) != find(v):
            union(u, v)
            mst.append((u, v, w))
            total_cost += w

    return mst, total_cost


# ---------------------------------------------------------------------------
# Validation and graph building
# ---------------------------------------------------------------------------


class MSTValidationError(Exception):
    """Raised when graph data is invalid for MST computation."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


def _validate_and_build_graph(
    vertices: list[str],
    edges: list[tuple[str, str, int | float]],
) -> tuple[dict[str, list[tuple[str, int | float]]], list[tuple[str, str, int | float]]]:
    """
    Validate vertices and edges and build adjacency list + edge list.
    Raises MSTValidationError if invalid.
    """
    if not vertices:
        raise MSTValidationError("At least one vertex is required.", {"vertices": vertices})

    vertex_set = set(vertices)
    if len(vertex_set) != len(vertices):
        raise MSTValidationError("Duplicate vertices are not allowed.", {"vertices": vertices})

    graph: dict[str, list[tuple[str, int | float]]] = {v: [] for v in vertices}
    edge_list: list[tuple[str, str, int | float]] = []

    for u, v, w in edges:
        if u not in vertex_set or v not in vertex_set:
            raise MSTValidationError(
                "Edge references a vertex not in the vertex list.",
                {"edge": (u, v, w), "vertices": vertices},
            )
        if u == v:
            raise MSTValidationError("Self-loops are not allowed.", {"edge": (u, v, w)})
        if not isinstance(w, (int, float)) or w < 0:
            raise MSTValidationError("Edge weight must be a non-negative number.", {"edge": (u, v, w)})
        graph[u].append((v, w))
        graph[v].append((u, w))
        edge_list.append((u, v, w))

    # Check connectivity (simple: from first vertex, BFS)
    visited: set[str] = set()
    stack = [vertices[0]]
    while stack:
        node = stack.pop()
        if node in visited:
            continue
        visited.add(node)
        for (neighbor, _) in graph[node]:
            if neighbor not in visited:
                stack.append(neighbor)
    if visited != vertex_set:
        raise MSTValidationError(
            "Graph must be connected for MST.",
            {"reachable": len(visited), "total": len(vertex_set)},
        )

    return graph, edge_list


# ---------------------------------------------------------------------------
# Public result types and service
# ---------------------------------------------------------------------------


@dataclass
class MSTResult:
    """Result of running a single MST algorithm."""

    algorithm_name: str
    edges: list[dict[str, Any]]  # [{"from": str, "to": str, "weight": number}, ...]
    total_weight: int | float
    execution_time_seconds: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "algorithm_name": self.algorithm_name,
            "edges": self.edges,
            "total_weight": self.total_weight,
            "execution_time_seconds": round(self.execution_time_seconds, 6),
        }


@dataclass
class MSTComparisonResult:
    """Result of comparing Prim's and Kruskal's on the same graph."""

    prim: MSTResult
    kruskal: MSTResult
    edges: list[tuple[str, str, int | float]]
    vertices: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "vertices": self.vertices,
            "edges": [
                {"from": u, "to": v, "weight": w}
                for u, v, w in self.edges
            ],
            "prim": self.prim.to_dict(),
            "kruskal": self.kruskal.to_dict(),
        }


class MSTService:
    """
    Service for running MST algorithms with timing and validation.
    """

    ALGORITHM_PRIM = "prim"
    ALGORITHM_KRUSKAL = "kruskal"

    @staticmethod
    def run_prim(
        vertices: list[str],
        edges: list[tuple[str, str, int | float]],
    ) -> MSTResult:
        """
        Run Prim's algorithm. Returns MSTResult with edges, total weight, execution time.
        """
        graph, _ = _validate_and_build_graph(vertices, edges)
        start = time.perf_counter()
        mst_edges, total_cost = _prims_algorithm(graph, vertices[0])
        elapsed = time.perf_counter() - start
        return MSTResult(
            algorithm_name="Prim's Algorithm",
            edges=[{"from": u, "to": v, "weight": w} for u, v, w in mst_edges],
            total_weight=total_cost,
            execution_time_seconds=elapsed,
        )

    @staticmethod
    def run_kruskal(
        vertices: list[str],
        edges: list[tuple[str, str, int | float]],
    ) -> MSTResult:
        """
        Run Kruskal's algorithm. Returns MSTResult with edges, total weight, execution time.
        """
        _, edge_list = _validate_and_build_graph(vertices, edges)
        start = time.perf_counter()
        mst_edges, total_cost = _kruskal_algorithm(edge_list, vertices)
        elapsed = time.perf_counter() - start
        return MSTResult(
            algorithm_name="Kruskal's Algorithm",
            edges=[{"from": u, "to": v, "weight": w} for u, v, w in mst_edges],
            total_weight=total_cost,
            execution_time_seconds=elapsed,
        )

    @classmethod
    def run_comparison(
        cls,
        vertices: list[str],
        edges: list[tuple[str, str, int | float]],
    ) -> MSTComparisonResult:
        """
        Run both algorithms and return comparison (same total weight expected).
        """
        graph, edge_list = _validate_and_build_graph(vertices, edges)
        # Run both with timing
        t0 = time.perf_counter()
        prim_edges, prim_cost = _prims_algorithm(graph, vertices[0])
        t_prim = time.perf_counter() - t0
        t1 = time.perf_counter()
        kruskal_edges, kruskal_cost = _kruskal_algorithm(edge_list, vertices)
        t_kruskal = time.perf_counter() - t1

        prim_result = MSTResult(
            algorithm_name="Prim's Algorithm",
            edges=[{"from": u, "to": v, "weight": w} for u, v, w in prim_edges],
            total_weight=prim_cost,
            execution_time_seconds=t_prim,
        )
        kruskal_result = MSTResult(
            algorithm_name="Kruskal's Algorithm",
            edges=[{"from": u, "to": v, "weight": w} for u, v, w in kruskal_edges],
            total_weight=kruskal_cost,
            execution_time_seconds=t_kruskal,
        )
        return MSTComparisonResult(
            prim=prim_result,
            kruskal=kruskal_result,
            edges=edges,
            vertices=vertices,
        )
