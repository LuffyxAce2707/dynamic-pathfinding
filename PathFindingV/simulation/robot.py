"""Robot state and movement behavior for grid simulations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from core.grid import Grid
from core.node import Node


Position = Tuple[int, int]


@dataclass
class Robot:
    grid: Grid
    position: Optional[Position] = None
    path: List[Node] = field(default_factory=list)
    move_interval: float = 0.5
    elapsed_time: float = 0.0
    path_index: int = 0
    moving: bool = False
    success: bool = False

    def __post_init__(self) -> None:
        if self.move_interval <= 0:
            raise ValueError("move_interval must be positive.")

    def set_position(self, row: int, col: int) -> None:
        if not self.grid.in_bounds(row, col):
            raise ValueError("Robot position is outside the grid.")
        if self.grid.is_cell_blocked(row, col):
            raise ValueError("Robot cannot start on a blocked cell.")

        self.position = (row, col)
        self.success = False

    def set_path(self, path: List[Node]) -> None:
        self.path = list(path)
        self.path_index = 0
        self.elapsed_time = 0.0
        self.success = False

        if path:
            self.position = (path[0].row, path[0].col)

    def start(self) -> bool:
        if not self.position or not self.path:
            return False

        self.moving = True
        self.success = False
        return True

    def stop(self) -> None:
        self.moving = False

    def reset(self) -> None:
        self.path = []
        self.path_index = 0
        self.elapsed_time = 0.0
        self.moving = False
        self.success = False
        self.position = None

    def update(self, delta_time: float) -> bool:
        if not self.moving:
            return False
        if delta_time < 0:
            raise ValueError("delta_time cannot be negative.")

        self.elapsed_time += delta_time
        if self.elapsed_time < self.move_interval:
            return False

        self.elapsed_time -= self.move_interval
        return self.move_one_step()

    def move_one_step(self) -> bool:
        if not self.moving or not self.position:
            return False

        if self.path_index + 1 >= len(self.path):
            self.moving = False
            self.success = True
            return True

        next_node = self.path[self.path_index + 1]
        if self.grid.is_cell_blocked(next_node.row, next_node.col):
            self.moving = False
            return False

        self.path_index += 1
        self.position = (next_node.row, next_node.col)

        if self.path_index == len(self.path) - 1:
            self.moving = False
            self.success = True

        return True
