"""Dynamic obstacle behavior and movement."""
from __future__ import annotations
from dataclasses import dataclass, field
import random
from typing import List, Tuple

Position = Tuple[int, int]
@dataclass
class DynamicObstacle:
    """
    Represents an obstacle that moves along a predefined path.

    Coordinates use (row, col).
    """

    obstacle_id: int
    path: List[Position]

    move_interval: float = 1.0
    path_index: int = 0

    direction: int = 1
    elapsed_time: float = 0.0
    active: bool = True
    random_mode: bool = False
    position_override: Position | None = None

    def __post_init__(self) -> None:
        if not self.path:
            raise ValueError("Obstacle path cannot be empty.")

        if self.move_interval <= 0:
            raise ValueError("move_interval must be positive.")

        if not 0 <= self.path_index < len(self.path):
            raise ValueError("Invalid path_index.")

        if self.direction not in (-1, 1):
            raise ValueError("direction must be -1 or 1.")

    @property
    def position(self) -> Position:
        """Return the current (row, col) position."""
        if self.position_override is not None:
            return self.position_override
        return self.path[self.path_index]

    def move_randomly(self, available_positions: List[Position]) -> bool:
        """Move to a randomly selected legal position, if one is available."""
        self.random_mode = True
        if not available_positions:
            return False

        self.position_override = random.choice(available_positions)
        return True

    def advance_randomly(
        self,
        delta_time: float,
        available_positions: List[Position],
    ) -> bool:
        """Advance the random walk when its movement interval expires."""
        if not self.active:
            return False
        if delta_time < 0:
            raise ValueError("delta_time cannot be negative.")

        self.elapsed_time += delta_time
        if self.elapsed_time < self.move_interval:
            return False

        self.elapsed_time %= self.move_interval
        return self.move_randomly(available_positions)

    def advance(self, delta_time: float) -> bool:
        """
        Update obstacle movement.

        Returns True if the obstacle changes position.
        Returns False otherwise.
        """
        if not self.active or len(self.path) <= 1:
            return False

        if delta_time < 0:
            raise ValueError("delta_time cannot be negative.")

        self.elapsed_time += delta_time

        if self.elapsed_time < self.move_interval:
            return False

        self.elapsed_time -= self.move_interval

        next_index = self.path_index + self.direction

        # Reverse direction when reaching either endpoint.
        if next_index >= len(self.path):
            self.direction = -1
            next_index = len(self.path) - 2

        elif next_index < 0:
            self.direction = 1
            next_index = 1

        self.path_index = next_index
        return True

    def reset(self) -> None:
        """Return the obstacle to its initial position."""
        self.path_index = 0
        self.direction = 1
        self.elapsed_time = 0.0
        self.active = True
        self.random_mode = False
        self.position_override = None
