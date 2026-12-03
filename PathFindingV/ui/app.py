"""Main application controller for grid actions and pathfinding algorithms."""
from __future__ import annotations
import pygame
import random
from config.settings import (
    GRID_WIDTH,
    GRID_HEIGHT,
    GRID_OFFSET_X,
    GRID_OFFSET_Y,
    DEFAULT_ROWS,
    DEFAULT_COLS,
)
from core.grid import Grid
from core.algorithms.bfs import bfs
from core.algorithms.dfs import dfs
from core.algorithms.dijkstra import dijkstra
from core.algorithms.astar import astar
from core.algorithms.repeated_astar import repeated_astar
from core.algorithms.d_star_lite import DStarLite
from environment.dynamic_obstacle import DynamicObstacle
from environment.environment_manager import EnvironmentManager
from simulation.simulation_manager import SimulationManager
from ui.renderer import Renderer
from ui.events import EventHandler

class PathfindingApp:
    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.width, self.height = self.screen.get_size()

        self.rows = DEFAULT_ROWS
        self.cols = DEFAULT_COLS

        self.grid = Grid(
            rows=self.rows,
            cols=self.cols,
            width=GRID_WIDTH,
            height=GRID_HEIGHT,
            offset_x=GRID_OFFSET_X,
            offset_y=GRID_OFFSET_Y,
        )
        self.environment = EnvironmentManager(self.grid)
        self._add_demo_dynamic_obstacles()

        pygame.font.init()
        font = pygame.font.Font(None, 20)

        self.renderer = Renderer(self.screen, self.grid, font)
        self.event_handler = EventHandler(self, self.grid)
        self.simulation = SimulationManager(
            self.grid,
            draw_callback=self.draw_and_update,
            move_interval=0.35,
        )

        self.environment_paused = False
        self.obstacle_speed = 1.2
        self.elapsed_time = 0.0
        self.robot_trail: list[tuple[int, int]] = []

        self.current_algorithm_name: str | None = None
        self.status_text: str | None = None

        self.allow_diagonal: bool = False

        self.current_action: str = "paint"

        self.stats: dict[str, float | None] = {
            "visited": 0.0,
            "path_length": 0.0,
            "total_cost": None,
        }

    def _add_demo_dynamic_obstacles(self) -> None:
        demo_obstacles = (
            DynamicObstacle(
                obstacle_id=1,
                path=[(10, col) for col in range(10, 17)],
                move_interval=1.2,
            ),
            DynamicObstacle(
                obstacle_id=2,
                path=[(row, 25) for row in range(20, 27)],
                move_interval=1.6,
            ),
        )

        for obstacle in demo_obstacles:
            self.environment.add_obstacle(obstacle)

    def resize(self, width: int, height: int) -> None:
        """Resize the Pygame surface, Grid, and responsive sidebar."""
        width = max(720, width)
        height = max(560, height)
        self.screen = pygame.display.set_mode(
            (width, height),
            pygame.RESIZABLE,
        )
        self.width = width
        self.height = height
        self.renderer.resize(width, height)
        grid_width = self.renderer.grid_width
        self.grid.resize(grid_width, height)
        self.environment.grid = self.grid
        self.environment._sync_grid_blocked_positions()
        self.simulation.grid = self.grid
        self.simulation.robot.grid = self.grid

    def update(self, delta_time: float) -> None:
        """Advance dynamic obstacles and synchronize their grid positions."""
        self.elapsed_time += delta_time
        if not self.environment_paused:
            self.environment.update(delta_time)
        if self.simulation.running:
            self.simulation.update(delta_time)
            if self.simulation.robot.success:
                self.set_status("Robot: reached the goal.")
            elif not self.simulation.running:
                self.set_status("Robot: stopped; no route available.")

        if self.simulation.robot.position is not None:
            self.grid._robot_position = self.simulation.robot.position
            position = self.simulation.robot.position
            if not self.robot_trail or self.robot_trail[-1] != position:
                self.robot_trail.append(position)
                if len(self.robot_trail) > 40:
                    self.robot_trail.pop(0)
            self.grid._robot_trail = list(self.robot_trail)
        else:
            self.grid._robot_position = None
            self.grid._robot_trail = list(self.robot_trail)

        if self.simulation.running:
            robot_state = "Moving"
        elif self.simulation.robot.success:
            robot_state = "Goal reached"
        else:
            robot_state = "Idle"

        self.stats.update({
            "replanning_operations": float(
                self.simulation.replanning_operations
            ),
            "elapsed_time": self.elapsed_time,
            "robot_state": robot_state,
            "obstacle_count": float(len(self.environment.obstacles)),
            "obstacle_paused": 1.0 if self.environment_paused else 0.0,
        })

    def toggle_environment_pause(self) -> None:
        self.environment_paused = not self.environment_paused
        state = "paused" if self.environment_paused else "running"
        self.set_status(f"Dynamic obstacles {state}.")

    def reset_dynamic_environment(self) -> None:
        self.environment.reset()
        self.set_status("Dynamic obstacles reset.")

    def clear_dynamic_environment(self) -> None:
        for obstacle_id in list(self.environment.obstacles):
            self.environment.remove_obstacle(obstacle_id)
        self.set_status("Dynamic obstacles cleared.")

    def add_dynamic_obstacle(self) -> None:
        candidates = [
            (row, col)
            for row in range(self.rows)
            for col in range(self.cols)
            if not self.grid.is_cell_blocked(row, col)
        ]
        if self.grid.start_node is not None:
            candidates = [
                position
                for position in candidates
                if position != (
                    self.grid.start_node.row,
                    self.grid.start_node.col,
                )
            ]
        if self.grid.end_node is not None:
            candidates = [
                position for position in candidates
                if position != (
                    self.grid.end_node.row,
                    self.grid.end_node.col,
                )
            ]
        if not candidates:
            self.set_status("No free cell available for a dynamic obstacle.")
            return

        row, col = random.choice(candidates)
        obstacle_id = max(self.environment.obstacles, default=0) + 1

        path = [(row, candidate_col) for candidate_col in range(
            max(0, col - 2),
            min(self.cols, col + 3),
        )]
        path = [
            position for position in path
            if not self.grid.is_cell_blocked(*position)
        ]
        if len(path) < 2:
            path = [(row, col), (row, col)]

        try:
            obstacle = DynamicObstacle(
                obstacle_id=obstacle_id,
                path=path,
                move_interval=self.obstacle_speed,
            )
            self.environment.add_obstacle(obstacle)
            self.set_status(
                f"Dynamic obstacle added. Count={len(self.environment.obstacles)}"
            )
        except ValueError as error:
            self.set_status(str(error))

    def remove_dynamic_obstacle(self) -> None:
        if not self.environment.obstacles:
            self.set_status("No dynamic obstacles to remove.")
            return

        obstacle_id = max(self.environment.obstacles)
        self.environment.remove_obstacle(obstacle_id)
        self.set_status(
            f"Dynamic obstacle removed. "
            f"Count={len(self.environment.obstacles)}"
        )

    def paint_random_walls(self, density: float = 0.12) -> int:
        """Paint random static walls on available cells and return the count."""
        if not 0.0 <= density <= 1.0:
            raise ValueError("density must be between 0 and 1.")

        candidates = [
            node
            for row in self.grid.nodes
            for node in row
            if not node.is_wall
            and not node.is_start
            and not node.is_end
            and not self.grid.is_dynamic_blocked(node.row, node.col)
        ]
        wall_count = min(
            len(candidates),
            round(len(candidates) * density),
        )
        if wall_count == 0:
            self.set_status("No free cells available for random walls.")
            return 0

        for node in random.sample(candidates, wall_count):
            node.make_wall()

        self.set_status(f"Painted {wall_count} random static walls.")
        return wall_count

    def change_obstacle_speed(self, multiplier: float) -> None:
        self.obstacle_speed = max(
            0.2,
            min(5.0, self.obstacle_speed * multiplier),
        )
        for obstacle in self.environment.obstacles.values():
            obstacle.move_interval = self.obstacle_speed
        self.set_status(f"Obstacle speed interval: {self.obstacle_speed:.1f}s")

    def start_robot(self) -> None:
        if not self._require_start_end():
            return

        started = self.simulation.start(
            self.grid.start_node,
            self.grid.end_node,
            self.allow_diagonal,
        )
        if started:
            self.set_status("Robot: simulation started.")
        else:
            self.set_status("Robot: no route to the goal.")

    def stop_robot(self) -> None:
        self.simulation.stop()
        self.grid._robot_position = None
        self.set_status("Robot: simulation stopped.")

    def set_action(self, action: str) -> None:
        self.current_action = action

        if action == "paint":
            self.set_status(
                "Mode: Draw walls (click/drag left mouse on grid)."
            )
        elif action == "start":
            self.set_status(
                "Mode: Set START (click a cell on the grid)."
            )
        elif action == "end":
            self.set_status(
                "Mode: Set END (click a cell on the grid)."
            )
        elif action == "delete":
            self.set_status(
                "Mode: Delete cells (click/drag left mouse)."
            )

    def set_status(self, text: str | None) -> None:
        self.status_text = text

    def toggle_diagonal(self) -> None:
        self.allow_diagonal = not self.allow_diagonal
        self.set_status(f"Allow diagonal: {self.allow_diagonal}")

    def _require_start_end(self) -> bool:
        """Trả về True nếu đã có start & end, nếu chưa thì set status và trả False."""
        if not self.grid.start_node or not self.grid.end_node:
            self.set_status("Hãy dùng nút Set START / Set END rồi mới chạy thuật toán.")
            return False
        return True

    def _reset_stats(self) -> None:
        self.stats = {
            "visited": 0.0,
            "path_length": 0.0,
            "total_cost": None,
        }

    def run_bfs(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "BFS"

        found, stats = bfs(
            self.grid,
            self.grid.start_node,
            self.grid.end_node,
            self.draw_and_update,
            self.allow_diagonal,
        )
        self.stats = stats

        if found:
            self.set_status(
                f"BFS: tìm thấy đường. Visited={int(stats['visited'])}, "
                f"length={int(stats['path_length'])}"
            )
        else:
            self.set_status("BFS: không tìm thấy đường đi.")

    def run_dfs(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "DFS"

        found, stats = dfs(
            self.grid,
            self.grid.start_node,
            self.grid.end_node,
            self.draw_and_update,
            self.allow_diagonal,
        )
        self.stats = stats

        if found:
            self.set_status(
                f"DFS: tìm thấy đường. Visited={int(stats['visited'])}, "
                f"length={int(stats['path_length'])}"
            )
        else:
            self.set_status("DFS: không tìm thấy đường đi.")

    def run_dijkstra(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "Dijkstra"

        found, stats = dijkstra(
            self.grid,
            self.grid.start_node,
            self.grid.end_node,
            self.draw_and_update,
            self.allow_diagonal,
        )
        self.stats = stats

        if found:
            total_cost = stats.get("total_cost", 0.0) or 0.0
            self.set_status(
                f"Dijkstra: tìm thấy đường. "
                f"Visited={int(stats['visited'])}, "
                f"length={int(stats['path_length'])}, "
                f"cost={total_cost:.2f}"
            )
        else:
            self.set_status("Dijkstra: không tìm thấy đường đi.")

    def run_astar(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "A*"

        found, stats = astar(
            self.grid,
            self.grid.start_node,
            self.grid.end_node,
            self.draw_and_update,
            self.allow_diagonal,
        )
        self.stats = stats

        if found:
            self.set_status(
                f"A*: tìm thấy đường. Visited={int(stats['visited'])}, "
                f"length={int(stats['path_length'])}"
            )
        else:
            self.set_status("A*: không tìm thấy đường đi.")

    def run_repeated_astar(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "Repeated A*"
        found, stats = repeated_astar(
            self.grid,
            self.grid.start_node,
            self.grid.end_node,
            self.draw_and_update,
            self.allow_diagonal,
        )
        self.stats = stats

        if found:
            self.set_status(
                f"Repeated A*: tìm thấy đường. "
                f"Visited={int(stats['visited'])}"
            )
        else:
            self.set_status("Repeated A*: không tìm thấy đường đi.")

    def run_d_star_lite(self) -> None:
        if not self._require_start_end():
            return

        self.current_algorithm_name = "D* Lite"
        planner = DStarLite(
            self.grid,
            allow_diagonal=self.allow_diagonal,
        )
        planner.initialize(
            self.grid.start_node,
            self.grid.end_node,
        )
        path = planner.get_path()

        self.grid.clear_path_only()
        if path:
            for node in path:
                if not node.is_start and not node.is_end:
                    node.mark_path()
            self.draw_and_update()
            self.stats = {
                "visited": float(planner.expanded_nodes),
                "path_length": float(max(0, len(path) - 1)),
                "total_cost": float(planner.g[self.grid.start_node]),
            }
            self.set_status(
                f"D* Lite: tìm thấy đường. "
                f"Visited={planner.expanded_nodes}"
            )
        else:
            self.stats = {
                "visited": float(planner.expanded_nodes),
                "path_length": 0.0,
                "total_cost": 0.0,
            }
            self.set_status("D* Lite: không tìm thấy đường đi.")

    def clear_path(self) -> None:
        """Clear search visualization while preserving walls, START and END."""
        self.grid.clear_path_only()
        self._reset_stats()
        self.set_status("Đã xoá đường đi.")

    def reset_grid(self) -> None:
        """Clear all cells, including walls, START and END."""
        self.grid.reset(keep_walls=False)
        self.simulation.reset()
        self.grid._robot_position = None
        self.robot_trail.clear()
        self._reset_stats()
        self.set_status("Static grid reset.")

    def handle_event(self, event: pygame.event.Event) -> None:
        self.event_handler.handle_event(event)

    def draw(self) -> None:
        self.renderer.draw(
            current_algorithm=self.current_algorithm_name,
            status_text=self.status_text,
            allow_diagonal=self.allow_diagonal,
            current_action=self.current_action,
            stats=self.stats,
        )

    def draw_and_update(self) -> None:
        self.draw()
        pygame.display.flip()