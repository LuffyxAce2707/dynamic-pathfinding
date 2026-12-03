"""Breadth-first search implementation for the pathfinding grid."""
from __future__ import annotations
from collections import deque
from typing import Callable, Dict, Optional, Set, Tuple
from core.grid import Grid
from core.node import Node

def reconstruct_path(
    came_from: Dict[Node, Optional[Node]],
    current: Node,
    draw_callback: Callable[[], None],
) -> int:
    path_length = 0

    while current in came_from and came_from[current] is not None:
        current = came_from[current]
        if not current.is_start and not current.is_end:
            current.mark_path()
        path_length += 1
        draw_callback()

    return path_length

def bfs(
    grid: Grid,
    start: Node,
    end: Node,
    draw_callback: Callable[[], None],
    allow_diagonal: bool = False,
) -> Tuple[bool, Dict[str, float]]:

    grid.clear_path_only()

    queue = deque([start])
    came_from: Dict[Node, Optional[Node]] = {start: None}
    visited: Set[Node] = set()

    start.mark_open()

    while queue:
        current = queue.popleft()

        if current not in visited:
            visited.add(current)

        if current is end:
            path_length = reconstruct_path(came_from, end, draw_callback)
            stats = {
                "visited": float(len(visited)),
                "path_length": float(path_length),
                "total_cost": None,
            }
            return True, stats

        if not current.is_start and not current.is_end:
            current.mark_closed()

        for neighbor in grid.get_neighbors(current, allow_diagonal=allow_diagonal):

            if neighbor in came_from:
                continue

            came_from[neighbor] = current

            if not neighbor.is_start and not neighbor.is_end:
                neighbor.mark_open()

            queue.append(neighbor)

        draw_callback()

    stats = {
        "visited": float(len(visited)),
        "path_length": 0.0,
        "total_cost": None,
    }
    return False, stats
