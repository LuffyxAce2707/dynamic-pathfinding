"""Dijkstra search implementation for weighted grid movement."""
from __future__ import annotations
import heapq
from typing import Callable, Dict, Optional, Tuple, List, Set
from core.grid import Grid
from core.node import Node
from math import sqrt

def reconstruct_path(
    came_from: Dict[Node, Optional[Node]],
    current: Node,
    draw_callback: Callable[[], None],
) -> int:
    """Mark the reconstructed path and return its number of steps."""
    path_length = 0

    while current in came_from and came_from[current] is not None:
        current = came_from[current]
        if not current.is_start and not current.is_end:
            current.mark_path()
        path_length += 1
        draw_callback()

    return path_length

def movement_cost(from_node: Node, to_node: Node) -> float:
    """Movement cost = geometric distance * destination terrain weight."""
    dr = abs(from_node.row - to_node.row)
    dc = abs(from_node.col - to_node.col)

    distance = sqrt(2.0) if dr == 1 and dc == 1 else 1.0
    terrain_weight = max(1, to_node.weight)

    return distance * terrain_weight

def dijkstra(
    grid: Grid,
    start: Node,
    end: Node,
    draw_callback: Callable[[], None],
    allow_diagonal: bool = False,
) -> Tuple[bool, Dict[str, float]]:
    """Find a minimum-cost path and return search statistics."""

    grid.clear_path_only()

    for row in grid:
        for node in row:
            node.g_cost = float("inf")
            node.f_cost = float("inf")

    start.g_cost = 0.0
    start.f_cost = 0.0

    came_from: Dict[Node, Optional[Node]] = {start: None}
    visited: Set[Node] = set()

    pq: List[Tuple[float, int, Node]] = []
    counter = 0

    heapq.heappush(pq, (start.f_cost, counter, start))
    start.mark_open()

    while pq:
        current_dist, _, current = heapq.heappop(pq)

        # Ignore stale queue entries left by later cost improvements.
        if current_dist > current.g_cost:
            continue

        if current in visited:
            continue

        visited.add(current)

        if current is end:
            path_length = reconstruct_path(came_from, end, draw_callback)
            total_cost = end.g_cost
            stats = {
                "visited": float(len(visited)),
                "path_length": float(path_length),
                "total_cost": float(total_cost),
            }
            return True, stats

        if not current.is_start and not current.is_end:
            current.mark_closed()

        for neighbor in grid.get_neighbors(current, allow_diagonal=allow_diagonal):
            if neighbor.is_wall:
                continue

            new_cost = current.g_cost + movement_cost(current, neighbor)

            if new_cost < neighbor.g_cost:
                neighbor.g_cost = new_cost
                neighbor.f_cost = new_cost
                came_from[neighbor] = current

                counter += 1
                heapq.heappush(
                    pq,
                    (neighbor.f_cost, counter, neighbor)
                )

                if not neighbor.is_start and not neighbor.is_end:
                    neighbor.mark_open()

        draw_callback()

    stats = {
        "visited": float(len(visited)),
        "path_length": 0.0,
        "total_cost": None,
    }
    return False, stats
