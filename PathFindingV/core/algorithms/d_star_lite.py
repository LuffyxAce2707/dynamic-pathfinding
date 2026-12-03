"""D* Lite incremental replanning for dynamic grid environments."""

from __future__ import annotations

import heapq
from math import inf, sqrt
from typing import Callable, Dict, Iterable, List, Optional, Tuple

from core.grid import Grid
from core.node import Node


class DStarLite:
    """Maintain g-values and rhs-values for incremental replanning."""

    def __init__(
        self,
        grid: Grid,
        allow_diagonal: bool = False,
    ) -> None:
        self.grid = grid
        self.allow_diagonal = allow_diagonal
        self.start: Optional[Node] = None
        self.goal: Optional[Node] = None
        self.g: Dict[Node, float] = {}
        self.rhs: Dict[Node, float] = {}
        self.queue: List[Tuple[Tuple[float, float], int, Node]] = []
        self.counter = 0
        self.queue_entries: Dict[Node, Tuple[float, float]] = {}
        self.replanning_operations = 0
        self.expanded_nodes = 0

    def initialize(self, start: Node, goal: Node) -> None:
        self.start = start
        self.goal = goal
        self.g = {node: inf for row in self.grid for node in row}
        self.rhs = {node: inf for row in self.grid for node in row}
        self.queue = []
        self.queue_entries = {}
        self.counter = 0
        self.rhs[goal] = 0.0
        self._insert(goal, self._calculate_key(goal))
        self._compute_shortest_path()

    def _heuristic(self, node: Node) -> float:
        if self.start is None:
            return 0.0

        row_distance = abs(node.row - self.start.row)
        col_distance = abs(node.col - self.start.col)
        if not self.allow_diagonal:
            return float(row_distance + col_distance)

        diagonal = min(row_distance, col_distance)
        straight = max(row_distance, col_distance) - diagonal
        return diagonal * sqrt(2.0) + straight

    def _calculate_key(self, node: Node) -> Tuple[float, float]:
        minimum = min(self.g[node], self.rhs[node])
        return (
            minimum + self._heuristic(node),
            minimum,
        )

    def _insert(
        self,
        node: Node,
        key: Tuple[float, float],
    ) -> None:
        if node in self.queue_entries:
            self.queue_entries.pop(node)

        self.queue_entries[node] = key
        self.counter += 1
        heapq.heappush(
            self.queue,
            (key, self.counter, node),
        )

    def _remove(self, node: Node) -> None:
        self.queue_entries.pop(node, None)

    def _neighbors(self, node: Node) -> Iterable[Node]:
        return self.grid.get_neighbors(
            node,
            allow_diagonal=self.allow_diagonal,
        )

    def _successors(self, node: Node) -> Iterable[Node]:
        for neighbor in self._neighbors(node):
            if neighbor.is_wall:
                continue
            yield neighbor

    def _predecessors(self, node: Node) -> Iterable[Node]:
        return self._successors(node)

    def _cost(self, first: Node, second: Node) -> float:
        if self.grid.is_cell_blocked(second.row, second.col):
            return inf

        row_distance = abs(first.row - second.row)
        col_distance = abs(first.col - second.col)
        distance = (
            sqrt(2.0)
            if row_distance == 1 and col_distance == 1
            else 1.0
        )
        return distance * max(1, second.weight)

    def _update_vertex(self, node: Node) -> None:
        if node is not self.goal:
            minimum = inf
            for successor in self._successors(node):
                candidate = (
                    self._cost(node, successor)
                    + self.g[successor]
                )
                minimum = min(minimum, candidate)
            self.rhs[node] = minimum

        if node in self.queue_entries:
            self._remove(node)

        if abs(self.g[node] - self.rhs[node]) > 1e-9:
            self._insert(node, self._calculate_key(node))

    def _compute_shortest_path(self) -> None:
        if self.start is None:
            return

        while self.queue:
            key, _, node = heapq.heappop(self.queue)
            if self.queue_entries.get(node) != key:
                continue

            self.queue_entries.pop(node)
            self.expanded_nodes += 1

            if (
                key >= self._calculate_key(self.start)
                and abs(self.g[self.start] - self.rhs[self.start]) <= 1e-9
            ):
                break

            if self.g[node] > self.rhs[node]:
                self.g[node] = self.rhs[node]
                for predecessor in self._predecessors(node):
                    self._update_vertex(predecessor)
            else:
                self.g[node] = inf
                self._update_vertex(node)
                for predecessor in self._predecessors(node):
                    self._update_vertex(predecessor)

    def update_changed_cells(
        self,
        changed_positions: Iterable[Tuple[int, int]],
    ) -> None:
        """Reprocess affected vertices after traversability changes."""

        self.replanning_operations += 1
        affected = set()

        for row, col in changed_positions:
            node = self.grid.get_node(row, col)
            if node is None:
                continue
            affected.add(node)
            affected.update(self._predecessors(node))

        for node in affected:
            self._update_vertex(node)
        self._compute_shortest_path()

    def get_path(self) -> List[Node]:
        if self.start is None or self.goal is None:
            return []
        if self.g[self.start] == inf:
            return []

        path = [self.start]
        current = self.start
        visited = set()

        while current is not self.goal:
            if current in visited:
                return []
            visited.add(current)

            candidates = [
                neighbor
                for neighbor in self._successors(current)
                if not self.grid.is_cell_blocked(
                    neighbor.row,
                    neighbor.col,
                )
            ]
            if not candidates:
                return []

            next_node = min(
                candidates,
                key=lambda node: (
                    self.g[node]
                    + self._cost(current, node)
                ),
            )
            if (
                next_node.g_cost
                < inf
                and next_node is not self.goal
            ):
                pass
            path.append(next_node)
            current = next_node

            if len(path) > self.grid.rows * self.grid.cols:
                return []

        return path
