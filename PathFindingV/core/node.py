"""Grid node state, algorithm costs, terrain weight, and Pygame rendering."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import List
import pygame

from config.settings import (
    COLOR_START,
    COLOR_END,
    COLOR_WALL,
    COLOR_EMPTY,
    COLOR_OPEN,
    COLOR_CLOSED,
    COLOR_PATH,
    COLOR_GRID_LINE,
)
@dataclass
class Node:
    row: int
    col: int
    size: int
    offset_x: int = 0
    offset_y: int = 0

    is_start: bool = False
    is_end: bool = False
    is_wall: bool = False

    in_open_set: bool = False
    in_closed_set: bool = False
    in_path: bool = False

    weight: int = 1

    g_cost: float = field(default=float("inf"))
    h_cost: float = 0.0
    f_cost: float = field(default=float("inf"))

    neighbors: List["Node"] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        self.x = self.offset_x + self.col * self.size
        self.y = self.offset_y + self.row * self.size
        self.rect = pygame.Rect(
            self.x,
            self.y,
            self.size,
            self.size,
        )

    def __hash__(self) -> int:
        return hash((self.row, self.col))

    def reset(self, keep_wall: bool = True) -> None:
        if not keep_wall:
            self.is_wall = False

        self.is_start = False
        self.is_end = False

        self.in_open_set = False
        self.in_closed_set = False
        self.in_path = False

        self.g_cost = float("inf")
        self.h_cost = 0.0
        self.f_cost = float("inf")

        self.weight = 1

    def clear_path_only(self) -> None:
        self.in_open_set = False
        self.in_closed_set = False
        self.in_path = False

        self.g_cost = float("inf")
        self.h_cost = 0.0
        self.f_cost = float("inf")

    def make_start(self) -> None:
        self.reset(keep_wall=False)

        self.is_start = True
        self.weight = 1

    def make_end(self) -> None:
        self.reset(keep_wall=False)

        self.is_end = True
        self.weight = 1

    def make_wall(self) -> None:
        if self.is_start or self.is_end:
            return

        self.clear_path_only()
        self.is_wall = True

    def make_empty(self) -> None:
        self.reset(keep_wall=False)

    def mark_open(self) -> None:
        self.in_open_set = True
        self.in_closed_set = False
        self.in_path = False

    def mark_closed(self) -> None:
        self.in_closed_set = True
        self.in_open_set = False
        self.in_path = False

    def mark_path(self) -> None:
        self.in_path = True
        self.in_open_set = False
        self.in_closed_set = False

    def increment_weight(self) -> None:
        if self.is_start or self.is_end or self.is_wall:
            return

        self.weight += 1

    def get_color(self) -> tuple[int, int, int]:

        if self.is_start:
            return COLOR_START

        if self.is_end:
            return COLOR_END

        if self.is_wall:
            return COLOR_WALL

        if self.in_path:
            return COLOR_PATH

        if self.in_closed_set:
            return COLOR_CLOSED

        if self.in_open_set:
            return COLOR_OPEN

        return COLOR_EMPTY

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(
            surface,
            self.get_color(),
            self.rect,
        )

        pygame.draw.rect(
            surface,
            COLOR_GRID_LINE,
            self.rect,
            1,
        )

    def __lt__(self, other: "Node") -> bool:

        if self.f_cost == other.f_cost:
            return (self.row, self.col) < (other.row, other.col)

        return self.f_cost < other.f_cost