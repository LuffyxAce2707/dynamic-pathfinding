"""Repeated A* search for replanning in changing grid environments."""

from __future__ import annotations

from math import inf
from typing import Callable, Dict, List, Optional, Tuple

from core.algorithms.astar import astar
from core.grid import Grid
from core.node import Node


class RepeatedAStar:
    """Run A* again from the robot's current position as blocked cells change."""

    def __init__(
        self,
        grid: Grid,
        allow_diagonal: bool = False,
    ) -> None:
        self.grid = grid
        self.allow_diagonal = allow_diagonal
        self.replanning_operations = 0
        self.expanded_nodes = 0

    def plan(
        self,
        start: Node,
        end: Node,
        draw_callback: Callable[[], None],
    ) -> Tuple[bool, Dict[str, float], List[Node]]:
        found, stats = astar(
            self.grid,
            start,
            end,
            draw_callback,
            self.allow_diagonal,
        )
        self.replanning_operations += 1
        self.expanded_nodes += int(stats["visited"])

        if not found:
            return False, stats, []

        path: List[Node] = []
        current = end
        while current is not start:
            path.append(current)
            predecessors = [
                neighbor
                for neighbor in self.grid.get_neighbors(
                    current,
                    allow_diagonal=self.allow_diagonal,
                )
                if neighbor.g_cost
                < inf
                and neighbor.g_cost
                < current.g_cost
            ]
            if not predecessors:
                break
            current = min(
                predecessors,
                key=lambda node: node.g_cost,
            )
        path.append(start)
        path.reverse()
        return True, stats, path


def repeated_astar(
    grid: Grid,
    start: Node,
    end: Node,
    draw_callback: Callable[[], None],
    allow_diagonal: bool = False,
) -> Tuple[bool, Dict[str, float]]:
    """Find a path, matching the standard algorithm interface."""

    planner = RepeatedAStar(grid, allow_diagonal)
    found, stats, _ = planner.plan(start, end, draw_callback)
    stats["replanning_operations"] = float(planner.replanning_operations)
    return found, stats
