"""Pygame event handling for mouse input and sidebar controls."""
from __future__ import annotations
from typing import TYPE_CHECKING
import pygame
from core.grid import Grid

if TYPE_CHECKING:
    from ui.app import PathfindingApp

class EventHandler:
    def __init__(self, app: "PathfindingApp", grid: Grid) -> None:
        self.app = app
        self.grid = grid

        self.left_mouse_held = False
        self.drag_action: str | None = None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.handle_mouse_down(event)

        elif event.type == pygame.MOUSEBUTTONUP:
            self.handle_mouse_up(event)

        elif event.type == pygame.MOUSEMOTION:
            self.handle_mouse_motion(event)

        elif event.type == pygame.KEYDOWN:
            self.handle_key_down(event)

    def handle_key_down(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_s:
            self.app.set_action("start")
        elif event.key == pygame.K_e:
            self.app.set_action("end")
        elif event.key == pygame.K_w:
            self.app.set_action("paint")
        elif event.key == pygame.K_d:
            self.app.set_action("delete")
        elif event.key == pygame.K_p:
            self.app.toggle_environment_pause()
        elif event.key == pygame.K_r:
            self.app.reset_dynamic_environment()
        elif event.key == pygame.K_SPACE:
            if self.app.simulation.running:
                self.app.stop_robot()
            else:
                self.app.start_robot()
        elif event.key == pygame.K_ESCAPE:
            self.app.clear_path()

    def handle_mouse_down(self, event: pygame.event.Event) -> None:
        x, y = event.pos

        if x >= self.app.renderer.grid_width:
            if event.button == 1:
                self._handle_sidebar_click(event.pos)
            return

        if event.button == 1:
            self.left_mouse_held = True

            if self.app.current_action in ("paint", "delete"):
                self.drag_action = self.app.current_action
            else:
                self.drag_action = None

            self._handle_left_click(event.pos)

        elif event.button == 3:
            self._handle_right_click(event.pos)

    def handle_mouse_up(self, event: pygame.event.Event) -> None:
        if event.button == 1:
            self.left_mouse_held = False
            self.drag_action = None

    def handle_mouse_motion(self, event: pygame.event.Event) -> None:
        x, y = event.pos
        if x >= self.app.renderer.grid_width:
            self.app.renderer.hovered_button = (
                self.app.renderer.get_button_at_pos(event.pos)
            )
            self.app.renderer.hovered_node = None
            return

        self.app.renderer.hovered_button = None
        node = self.grid.get_node_from_pos(x, y)
        self.app.renderer.hovered_node = node

        if not self.left_mouse_held:
            return
        if not event.buttons[0]:
            return
        if self.drag_action not in ("paint", "delete"):
            return
        if x >= self.app.renderer.grid_width:
            return

        if node is None:
            return

        self._apply_grid_action(node, self.drag_action)

    def _handle_sidebar_click(self, pos: tuple[int, int]) -> None:
        btn_id = self.app.renderer.get_button_at_pos(pos)

        if not btn_id:
            return

        if btn_id == "tab_modes":
            self.app.renderer.set_sidebar_tab("Modes")
        elif btn_id == "tab_algorithms":
            self.app.renderer.set_sidebar_tab("Algorithms")
        elif btn_id == "tab_environment":
            self.app.renderer.set_sidebar_tab("Environment")
        elif btn_id == "tab_stats":
            self.app.renderer.set_sidebar_tab("Stats")

        if btn_id == "mode_start":
            self.app.set_action("start")

        elif btn_id == "mode_end":
            self.app.set_action("end")

        elif btn_id == "mode_paint":
            self.app.set_action("paint")

        elif btn_id == "mode_delete":
            self.app.set_action("delete")

        elif btn_id == "algo_bfs":
            self.app.run_bfs()

        elif btn_id == "algo_dfs":
            self.app.run_dfs()

        elif btn_id == "algo_dijkstra":
            self.app.run_dijkstra()

        elif btn_id == "algo_astar":
            self.app.run_astar()

        elif btn_id == "algo_repeated_astar":
            self.app.run_repeated_astar()

        elif btn_id == "algo_d_star_lite":
            self.app.run_d_star_lite()

        elif btn_id == "clear":
            self.app.clear_path()

        elif btn_id == "reset":
            self.app.reset_grid()

        elif btn_id == "toggle_diag":
            self.app.toggle_diagonal()

        elif btn_id == "robot":
            if self.app.simulation.running:
                self.app.stop_robot()
            else:
                self.app.start_robot()

        elif btn_id == "random_walls":
            self.app.paint_random_walls()

        elif btn_id == "pause_environment":
            self.app.toggle_environment_pause()

        elif btn_id == "reset_environment":
            self.app.reset_dynamic_environment()

        elif btn_id == "clear_environment":
            self.app.clear_dynamic_environment()

        elif btn_id == "add_obstacle":
            self.app.add_dynamic_obstacle()

        elif btn_id == "remove_obstacle":
            self.app.remove_dynamic_obstacle()

        elif btn_id == "speed_down":
            self.app.change_obstacle_speed(0.8)

        elif btn_id == "speed_up":
            self.app.change_obstacle_speed(1.25)

    def _handle_left_click(self, pos: tuple[int, int]) -> None:
        x, y = pos

        if x >= self.app.renderer.grid_width:
            return

        node = self.grid.get_node_from_pos(x, y)

        if node is None:
            return

        self._apply_grid_action(node, self.app.current_action)

    def _apply_grid_action(self, node, action: str) -> None:

        if action == "start":
            if self.grid.start_node is not None:
                if self.grid.start_node is not node:
                    self.grid.start_node.make_empty()

            if node.is_end:
                node.make_empty()
                self.grid.end_node = None

            self.grid.set_start(node)

        elif action == "end":
            if self.grid.end_node is not None:
                if self.grid.end_node is not node:
                    self.grid.end_node.make_empty()

            if node.is_start:
                node.make_empty()
                self.grid.start_node = None

            self.grid.set_end(node)

        elif action == "paint":
            node.make_wall()

        elif action == "delete":
            if not node.is_start and not node.is_end:
                node.make_empty()

    def _handle_right_click(self, pos: tuple[int, int]) -> None:
        x, y = pos

        if x >= self.app.renderer.grid_width:
            return

        node = self.grid.get_node_from_pos(x, y)

        if node is None:
            return

        if node.is_start or node.is_end:
            return

        node.make_empty()
