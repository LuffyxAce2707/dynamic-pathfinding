"""Grid container for nodes, neighbor access, state resets, and rendering."""
from __future__ import annotations
from typing import List, Optional
import pygame
from .node import Node
class Grid:
    def __init__(
        self,
        rows: int,
        cols: int,
        width: int,
        height: int,
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> None:

        self.rows = rows
        self.cols = cols
        self.width = width
        self.height = height
        self.offset_x = offset_x
        self.offset_y = offset_y

        self.cell_size = min(width // cols, height // rows)

        self.nodes: List[List[Node]] = [
            [
                Node(
                    row=r,
                    col=c,
                    size=self.cell_size,
                    offset_x=self.offset_x,
                    offset_y=self.offset_y,
                )
                for c in range(self.cols)
            ]
            for r in range(self.rows)
        ]

        self.start_node: Optional[Node] = None
        self.end_node: Optional[Node] = None
        # Positions currently occupied by dynamic obstacles.
        # Coordinates use (row, col).
        self.dynamic_blocked_positions: set[tuple[int, int]] = set()

    def in_bounds(self, row: int, col: int) -> bool:
        return 0 <= row < self.rows and 0 <= col < self.cols

    def get_node(self, row: int, col: int) -> Optional[Node]:
        if not self.in_bounds(row, col):
            return None

        return self.nodes[row][col]

    def get_node_from_pos(self, x: int, y: int) -> Optional[Node]:

        if not (
            self.offset_x <= x < self.offset_x + self.cols * self.cell_size
            and self.offset_y <= y < self.offset_y + self.rows * self.cell_size
        ):
            return None

        col = (x - self.offset_x) // self.cell_size
        row = (y - self.offset_y) // self.cell_size

        return self.get_node(row, col)

    def set_start(self, node: Node) -> None:

        if node is self.end_node:
            return

        if self.start_node is not None:
            self.start_node.is_start = False

        self.start_node = node
        node.make_start()

    def set_end(self, node: Node) -> None:
        if node is self.start_node:
            return

        if self.end_node is not None:
            self.end_node.is_end = False

        self.end_node = node
        node.make_end()

    def reset(self, keep_walls: bool = True) -> None:
        for row in self.nodes:
            for node in row:
                node.reset(keep_wall=keep_walls)

        self.start_node = None
        self.end_node = None

    def clear_path_only(self) -> None:
        for row in self.nodes:
            for node in row:
                node.clear_path_only()

    def resize(
        self,
        width: int,
        height: int,
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> None:
        """Resize the Grid while preserving node types and terrain weights."""
        snapshot: list[list[dict[str, object]]] = []
        for row in self.nodes:
            snapshot_row = []
            for node in row:
                snapshot_row.append({
                    "is_start": node.is_start,
                    "is_end": node.is_end,
                    "is_wall": node.is_wall,
                    "weight": node.weight,
                    "in_open_set": node.in_open_set,
                    "in_closed_set": node.in_closed_set,
                    "in_path": node.in_path,
                })
            snapshot.append(snapshot_row)

        self.width = width
        self.height = height
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.cell_size = min(width // self.cols, height // self.rows)

        self.nodes = [
            [
                Node(
                    row=row,
                    col=col,
                    size=self.cell_size,
                    offset_x=self.offset_x,
                    offset_y=self.offset_y,
                )
                for col in range(self.cols)
            ]
            for row in range(self.rows)
        ]

        for row in range(self.rows):
            for col in range(self.cols):
                old = snapshot[row][col]
                node = self.nodes[row][col]
                node.is_start = bool(old["is_start"])
                node.is_end = bool(old["is_end"])
                node.is_wall = bool(old["is_wall"])
                node.weight = int(old["weight"])
                node.in_open_set = bool(old["in_open_set"])
                node.in_closed_set = bool(old["in_closed_set"])
                node.in_path = bool(old["in_path"])

                if node.is_start:
                    self.start_node = node
                if node.is_end:
                    self.end_node = node

    def set_dynamic_blocked_positions(
    self,
    positions: set[tuple[int, int]]
    ) -> None:
        """Update the current positions occupied by dynamic obstacles."""
        self.dynamic_blocked_positions = set(positions)


    def is_dynamic_blocked(self, row: int, col: int) -> bool:
        """Check whether a cell is occupied by a dynamic obstacle."""
        return (row, col) in self.dynamic_blocked_positions


    def is_cell_blocked(self, row: int, col: int) -> bool:
        """Check both static walls and dynamic obstacles."""
        if not self.in_bounds(row, col):
            return True

        return (
            self.nodes[row][col].is_wall
            or self.is_dynamic_blocked(row, col)
        )

    def get_neighbors(
        self,
        node: Node,
        allow_diagonal: bool = False,
    ) -> list[Node]:

        neighbors: list[Node] = []

        directions = [
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0),
        ]

        if allow_diagonal:
            directions.extend([
                (-1, -1),
                (-1, 1),
                (1, -1),
                (1, 1),
            ])

        for dx, dy in directions:
            n_row = node.row + dy
            n_col = node.col + dx

            if not self.in_bounds(n_row, n_col):
                continue

            # Reject static walls and dynamic obstacles.
            if self.is_cell_blocked(n_row, n_col):
                continue

            # Prevent diagonal corner cutting.
            if dx != 0 and dy != 0:
                side_1_blocked = self.is_cell_blocked(
                    node.row, n_col
                )

                side_2_blocked = self.is_cell_blocked(
                    n_row, node.col
                )

                if side_1_blocked or side_2_blocked:
                    continue

            neighbors.append(self.nodes[n_row][n_col])

        return neighbors

    def draw(self, surface: pygame.Surface) -> None:

        for row in self.nodes:
            for node in row:
                node.draw(surface)

    def __iter__(self):
        return iter(self.nodes)
