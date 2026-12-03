"""Environment lifecycle and obstacle coordination."""

from __future__ import annotations

from typing import Dict, Set, Tuple

from core.grid import Grid
from environment.dynamic_obstacle import DynamicObstacle


Position = Tuple[int, int]


class EnvironmentManager:
    """
    Manages dynamic obstacles in the grid environment.

    Dynamic obstacles are tracked separately from static walls.
    They never modify Node.is_wall.
    """

    def __init__(self, grid: Grid) -> None:
        self.grid = grid
        self.obstacles: Dict[int, DynamicObstacle] = {}

    def _is_inside_grid(self, position: Position) -> bool:
        row, col = position
        return self.grid.in_bounds(row, col)

    def _is_static_blocked(self, position: Position) -> bool:
        row, col = position
        node = self.grid.get_node(row, col)

        if node is None:
            return True

        return (
            node.is_wall
            or node.is_start
            or node.is_end
        )

    def _is_occupied(
        self,
        position: Position,
        ignore_obstacle_id: int | None = None,
    ) -> bool:
        for obstacle_id, obstacle in self.obstacles.items():
            if obstacle_id == ignore_obstacle_id:
                continue

            if obstacle.active and obstacle.position == position:
                return True

        return False

    def _validate_path(self, obstacle: DynamicObstacle) -> None:
        """Validate every position in an obstacle's predefined path."""

        for position in obstacle.path:
            if not self._is_inside_grid(position):
                raise ValueError(
                    f"Obstacle {obstacle.obstacle_id} has "
                    f"out-of-grid position: {position}"
                )

            if self._is_static_blocked(position):
                raise ValueError(
                    f"Obstacle {obstacle.obstacle_id} path "
                    f"contains a wall or endpoint: {position}"
                )

    def _sync_grid_blocked_positions(self) -> None:
        """Synchronize dynamic obstacle positions with the grid."""
        self.grid.set_dynamic_blocked_positions(
            self.get_blocked_positions()
        )

    def _available_random_moves(
        self,
        obstacle: DynamicObstacle,
    ) -> list[Position]:
        row, col = obstacle.position
        candidates = [
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1),
        ]
        return [
            position
            for position in candidates
            if self._is_inside_grid(position)
            and not self._is_static_blocked(position)
            and not self._is_occupied(
                position,
                ignore_obstacle_id=obstacle.obstacle_id,
            )
        ]

    def add_obstacle(self, obstacle: DynamicObstacle) -> None:
        """Add an obstacle after validating its path and initial position."""

        obstacle_id = obstacle.obstacle_id

        if obstacle_id in self.obstacles:
            raise ValueError(
                f"Obstacle ID {obstacle_id} already exists."
            )

        self._validate_path(obstacle)

        if self._is_occupied(obstacle.position):
            raise ValueError(
                f"Initial position {obstacle.position} is occupied."
            )

        self.obstacles[obstacle_id] = obstacle
        self._sync_grid_blocked_positions()

    def remove_obstacle(self, obstacle_id: int) -> bool:
        """Remove an obstacle. Return False if its ID does not exist."""

        if obstacle_id not in self.obstacles:
            return False

        del self.obstacles[obstacle_id]
        self._sync_grid_blocked_positions()
        return True

    def update(self, delta_time: float) -> None:
        """
        Advance all active obstacles.

        A move is rejected if its destination is outside the grid,
        a static wall, a START/END cell, or occupied by another obstacle.
        """

        if delta_time < 0:
            raise ValueError("delta_time cannot be negative.")

        for obstacle in self.obstacles.values():
            if not obstacle.active:
                continue

            if obstacle.random_mode:
                obstacle.advance_randomly(
                    delta_time,
                    self._available_random_moves(obstacle),
                )
                continue

            old_index = obstacle.path_index
            old_direction = obstacle.direction
            old_position_override = obstacle.position_override

            moved = obstacle.advance(delta_time)

            if not moved:
                continue

            new_position = obstacle.position

            blocked_by_obstacle = self._is_occupied(
                new_position,
                ignore_obstacle_id=obstacle.obstacle_id,
            )
            blocked_by_static_geometry = (
                not self._is_inside_grid(new_position)
                or self._is_static_blocked(new_position)
            )

            if blocked_by_obstacle or blocked_by_static_geometry:
                obstacle.path_index = old_index
                obstacle.direction = old_direction
                obstacle.position_override = old_position_override
                obstacle.elapsed_time = 0.0
                if blocked_by_static_geometry and not blocked_by_obstacle:
                    obstacle.move_randomly(
                        self._available_random_moves(obstacle)
                    )

        self._sync_grid_blocked_positions()

    def get_blocked_positions(self) -> Set[Position]:
        """Return positions occupied by active dynamic obstacles."""

        return {
            obstacle.position
            for obstacle in self.obstacles.values()
            if obstacle.active
        }

    def is_blocked(self, row: int, col: int) -> bool:
        """Check whether a cell is occupied by a dynamic obstacle."""

        return (row, col) in self.get_blocked_positions()

    def reset(self) -> None:
        """Reset every obstacle to its initial position."""

        for obstacle in self.obstacles.values():
            obstacle.reset()

        self._sync_grid_blocked_positions()