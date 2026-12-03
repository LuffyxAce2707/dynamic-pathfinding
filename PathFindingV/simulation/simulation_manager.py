"""Simulation lifecycle and frame updates."""

from __future__ import annotations

import heapq
from math import sqrt
from typing import Callable, List, Optional, Tuple

from core.grid import Grid
from core.node import Node
from simulation.robot import Robot


class SimulationManager:
    def __init__(
        self,
        grid: Grid,
        draw_callback: Optional[Callable[[], None]] = None,
        move_interval: float = 0.5,
    ) -> None:
        self.grid = grid
        self.robot = Robot(grid, move_interval=move_interval)
        self.draw_callback = draw_callback
        self.running = False
        self.target: Optional[Node] = None
        self.allow_diagonal = False
        self.replanning_operations = 0

    def plan_path(
        self,
        start: Node,
        end: Node,
        allow_diagonal: bool = False,
    ) -> List[Node]:
        """Calculate an A* path from start to end using the current Grid."""

        came_from: dict[Node, Optional[Node]] = {start: None}
        g_cost: dict[Node, float] = {start: 0.0}
        counter = 0
        queue: list[Tuple[float, int, Node]] = []

        def heuristic(node: Node) -> float:
            row_distance = abs(node.row - end.row)
            col_distance = abs(node.col - end.col)
            if not allow_diagonal:
                return float(row_distance + col_distance)

            diagonal = min(row_distance, col_distance)
            straight = max(row_distance, col_distance) - diagonal
            return diagonal * sqrt(2.0) + straight

        heapq.heappush(queue, (heuristic(start), counter, start))

        while queue:
            _, _, current = heapq.heappop(queue)

            if current is end:
                path: List[Node] = []
                cursor: Optional[Node] = end
                while cursor is not None:
                    path.append(cursor)
                    cursor = came_from[cursor]
                path.reverse()
                return path

            for neighbor in self.grid.get_neighbors(
                current,
                allow_diagonal=allow_diagonal,
            ):
                if neighbor.is_wall:
                    continue

                row_distance = abs(current.row - neighbor.row)
                col_distance = abs(current.col - neighbor.col)
                distance = (
                    sqrt(2.0)
                    if row_distance == 1 and col_distance == 1
                    else 1.0
                )
                new_cost = g_cost[current] + distance * max(1, neighbor.weight)

                if new_cost < g_cost.get(neighbor, float("inf")):
                    g_cost[neighbor] = new_cost
                    came_from[neighbor] = current
                    counter += 1
                    heapq.heappush(
                        queue,
                        (new_cost + heuristic(neighbor), counter, neighbor),
                    )

        return []

    def start(
        self,
        start: Node,
        end: Node,
        allow_diagonal: bool = False,
    ) -> bool:
        path = self.plan_path(start, end, allow_diagonal)
        if not path:
            self.running = False
            return False

        self.target = end
        self.allow_diagonal = allow_diagonal
        self.replanning_operations = 0
        self.robot.set_position(start.row, start.col)
        self.robot.set_path(path)
        if not self.robot.start():
            self.running = False
            return False

        self.running = True
        return True

    def stop(self) -> None:
        self.running = False
        self.robot.stop()

    def reset(self) -> None:
        self.running = False
        self.robot.reset()
        self.target = None
        self.replanning_operations = 0

    def update(self, delta_time: float) -> bool:
        if not self.running:
            return False

        if (
            self.target is not None
            and self.robot.path_index + 1 < len(self.robot.path)
        ):
            next_node = self.robot.path[self.robot.path_index + 1]
            if self.grid.is_cell_blocked(next_node.row, next_node.col):
                position = self.robot.position
                if position is not None:
                    current = self.grid.get_node(position[0], position[1])
                    if current is not None:
                        new_path = self.plan_path(
                            current,
                            self.target,
                            self.allow_diagonal,
                        )
                        if not new_path:
                            self.running = False
                            self.robot.stop()
                            return False

                        self.replanning_operations += 1
                        self.robot.set_path(new_path)

        moved = self.robot.update(delta_time)
        if self.draw_callback is not None:
            self.draw_callback()

        if self.robot.success or not self.robot.moving:
            self.running = False
        return moved
