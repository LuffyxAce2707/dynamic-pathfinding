"""Pygame rendering for the tabbed interface and pathfinding Grid."""

from __future__ import annotations

from typing import Dict, Optional

import pygame

from config.settings import (
    BG_COLOR,
    COLOR_DYNAMIC_OBSTACLE,
    COLOR_ROBOT,
    SIDEBAR_BG_COLOR,
)
from core.grid import Grid


class Renderer:
    def __init__(
        self,
        screen: pygame.Surface,
        grid: Grid,
        font: pygame.font.Font,
    ) -> None:
        self.screen = screen
        self.grid = grid
        self.font = font
        self.font_small = pygame.font.Font(None, 16)
        self.font_title = pygame.font.Font(None, 30)
        self.sidebar_tab = "Modes"
        self.hovered_button: Optional[str] = None
        self.hovered_node = None
        self.resize(*screen.get_size())

    def resize(self, width: int, height: int) -> None:
        """Rebuild controls for the current window and sidebar size."""
        self.sidebar_width = min(300, max(220, int(width * 0.27)))
        self.grid_width = width - self.sidebar_width
        self.window_height = height
        self.font = pygame.font.Font(
            None,
            max(14, min(20, int(height / 35))),
        )
        self.font_small = pygame.font.Font(
            None,
            max(12, min(16, int(height / 44))),
        )
        self.font_title = pygame.font.Font(
            None,
            max(24, min(30, int(height / 23))),
        )

        x = self.grid_width + 24
        tab_width = (self.sidebar_width - 48) // 4
        tab_y = 54
        self.buttons: Dict[str, pygame.Rect] = {
            "tab_modes": pygame.Rect(x, tab_y, tab_width, 30),
            "tab_algorithms": pygame.Rect(
                x + tab_width,
                tab_y,
                tab_width,
                30,
            ),
            "tab_environment": pygame.Rect(
                x + tab_width * 2,
                tab_y,
                tab_width,
                30,
            ),
            "tab_stats": pygame.Rect(
                x + tab_width * 3,
                tab_y,
                tab_width,
                30,
            ),
        }

        content_x = x
        content_w = self.sidebar_width - 48
        content_y = 98
        available_height = max(
            240,
            height - content_y - 48,
        )
        button_h = max(28, min(34, int((available_height - 100) / 12)))
        gap = max(4, min(8, int(button_h * 0.22)))

        mode_names = ("mode_start", "mode_end", "mode_paint", "mode_delete")
        for index, button_id in enumerate(mode_names):
            self.buttons[button_id] = pygame.Rect(
                content_x,
                content_y + index * (button_h + gap),
                content_w,
                button_h,
            )

        algorithm_names = (
            "algo_bfs",
            "algo_dfs",
            "algo_dijkstra",
            "algo_astar",
            "algo_repeated_astar",
            "algo_d_star_lite",
        )
        for index, button_id in enumerate(algorithm_names):
            self.buttons[button_id] = pygame.Rect(
                content_x,
                content_y + index * (button_h + gap),
                content_w,
                button_h,
            )

        environment_names = (
            "pause_environment",
            "reset_environment",
            "clear_environment",
            "add_obstacle",
            "remove_obstacle",
            "speed_down",
            "speed_up",
        )
        for index, button_id in enumerate(environment_names):
            self.buttons[button_id] = pygame.Rect(
                content_x,
                content_y + index * (button_h + gap),
                content_w,
                button_h,
            )

        action_names = (
            "clear",
            "reset",
            "toggle_diag",
            "robot",
            "random_walls",
        )
        action_y = max(
            content_y + 240,
            min(
                390,
                height - 48 - len(action_names) * (button_h + gap) - 8,
            ),
        )
        for index, button_id in enumerate(action_names):
            self.buttons[button_id] = pygame.Rect(
                content_x,
                action_y + index * (button_h + gap),
                content_w,
                button_h,
            )

    def get_button_at_pos(self, pos: tuple[int, int]) -> Optional[str]:
        tab_ids = (
            "tab_modes",
            "tab_algorithms",
            "tab_environment",
            "tab_stats",
        )
        for button_id, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if button_id in tab_ids:
                    return button_id

                if self.sidebar_tab == "Modes":
                    if button_id in (
                        "mode_start",
                        "mode_end",
                        "mode_paint",
                        "mode_delete",
                        "clear",
                        "reset",
                        "toggle_diag",
                        "robot",
                        "random_walls",
                    ):
                        return button_id

                if self.sidebar_tab == "Algorithms":
                    if button_id in (
                        "algo_bfs",
                        "algo_dfs",
                        "algo_dijkstra",
                        "algo_astar",
                        "algo_repeated_astar",
                        "algo_d_star_lite",
                    ):
                        return button_id

                if self.sidebar_tab == "Environment":
                    if button_id in (
                        "pause_environment",
                        "reset_environment",
                        "clear_environment",
                        "add_obstacle",
                        "remove_obstacle",
                        "speed_down",
                        "speed_up",
                        "clear",
                        "reset",
                        "toggle_diag",
                        "robot",
                    ):
                        return button_id

        return None

    def set_sidebar_tab(self, tab: str) -> None:
        self.sidebar_tab = tab

    def _fit_text(
        self,
        text: str,
        max_width: int,
        font: pygame.font.Font,
    ) -> pygame.Surface:
        if font.size(text)[0] <= max_width:
            return font.render(text, True, (245, 245, 245))

        candidate = text
        while candidate and font.size(candidate + "...")[0] > max_width:
            candidate = candidate[:-1]
        return font.render(candidate + "...", True, (245, 245, 245))

    def draw(
        self,
        current_algorithm: Optional[str],
        status_text: Optional[str],
        allow_diagonal: bool,
        current_action: str,
        stats: dict[str, float | int | str | None],
    ) -> None:
        self.screen.fill(BG_COLOR)
        self.grid.draw(self.screen)
        self._draw_hover_outline()
        self._draw_dynamic_obstacles()
        self._draw_robot()
        self._draw_robot_trail()
        self._draw_legend()

        sidebar_rect = pygame.Rect(
            self.grid_width,
            0,
            self.sidebar_width,
            self.window_height,
        )
        pygame.draw.rect(
            self.screen,
            SIDEBAR_BG_COLOR,
            sidebar_rect,
        )

        self._draw_header(status_text)
        self._draw_tabs()

        if self.sidebar_tab == "Modes":
            self._draw_mode_panel(current_action)
        elif self.sidebar_tab == "Algorithms":
            self._draw_algo_panel(current_algorithm)
        elif self.sidebar_tab == "Environment":
            self._draw_environment_panel(stats)
        else:
            self._draw_stats_panel(current_algorithm, stats)

        self._draw_status_bar(status_text)
        self._draw_tooltip()

        if current_algorithm == "Dijkstra":
            self.draw_weights()

    def _draw_header(self, status_text: Optional[str]) -> None:
        title = self.font_title.render(
            "Pathfinding",
            True,
            (240, 240, 240),
        )
        self.screen.blit(title, (self.grid_width + 24, 14))

    def _draw_status_bar(self, status_text: Optional[str]) -> None:
        bar = pygame.Rect(
            self.grid_width,
            self.window_height - 48,
            self.sidebar_width,
            48,
        )
        pygame.draw.rect(self.screen, (26, 26, 26), bar)
        pygame.draw.line(
            self.screen,
            (90, 90, 90),
            (self.grid_width, self.window_height - 48),
            (self.grid_width + self.sidebar_width, self.window_height - 48),
        )
        text = status_text or "Ready"
        surf = self._fit_text(
            text,
            self.sidebar_width - 24,
            self.font_small,
        )
        self.screen.blit(surf, (self.grid_width + 12, self.window_height - 34))

    def _draw_tabs(self) -> None:
        tabs = (
            ("tab_modes", "Modes"),
            ("tab_algorithms", "Algorithms"),
            ("tab_environment", "Environment"),
            ("tab_stats", "Stats"),
        )
        for button_id, label in tabs:
            rect = self.buttons[button_id]
            active = self.sidebar_tab == label
            pygame.draw.rect(
                self.screen,
                (80, 170, 110) if active else (60, 60, 60),
                rect,
                border_radius=7,
            )
            pygame.draw.rect(
                self.screen,
                (220, 255, 220) if active else (140, 140, 140),
                rect,
                1,
                border_radius=7,
            )
            text = self._fit_text(
                label,
                rect.width - 8,
                self.font_small,
            )
            self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_mode_panel(self, current_action: str) -> None:
        self._draw_panel("Modes", ("mode_start", "mode_delete"))
        actions = (
            ("mode_start", "Set START"),
            ("mode_end", "Set END"),
            ("mode_paint", "Paint walls"),
            ("mode_delete", "Delete"),
        )
        for button_id, label in actions:
            self._draw_button(
                button_id,
                label,
                active=(
                    current_action
                    == button_id.removeprefix("mode_")
                ),
            )

        self._draw_action_buttons(include_random_walls=True)

    def _draw_algo_panel(self, current_algorithm: Optional[str]) -> None:
        algorithms = (
            ("algo_bfs", "BFS"),
            ("algo_dfs", "DFS"),
            ("algo_dijkstra", "Dijkstra"),
            ("algo_astar", "A*"),
            ("algo_repeated_astar", "Repeated A*"),
            ("algo_d_star_lite", "D* Lite"),
        )
        self._draw_panel(
            "Algorithm",
            ("algo_bfs", "algo_d_star_lite"),
        )
        for button_id, label in algorithms:
            active_name = {
                "algo_bfs": "BFS",
                "algo_dfs": "DFS",
                "algo_dijkstra": "Dijkstra",
                "algo_astar": "A*",
                "algo_repeated_astar": "Repeated A*",
                "algo_d_star_lite": "D* Lite",
            }[button_id]
            self._draw_button(
                button_id,
                label,
                active=(current_algorithm == active_name),
            )

    def _draw_environment_panel(
        self,
        stats: dict[str, float | int | str | None],
    ) -> None:
        controls = (
            ("pause_environment", "Pause" if not bool(stats.get("obstacle_paused", 0)) else "Resume"),
            ("reset_environment", "Reset obstacles"),
            ("clear_environment", "Clear obstacles"),
            ("add_obstacle", "Add obstacle"),
            ("remove_obstacle", "Remove obstacle"),
            ("speed_down", "Faster"),
            ("speed_up", "Slower"),
        )
        self._draw_panel(
            "Dynamic Environment",
            ("pause_environment", "speed_up"),
        )
        for button_id, label in controls:
            self._draw_button(button_id, label, active=False)

        self._draw_action_buttons()

    def _draw_action_buttons(
        self,
        include_random_walls: bool = False,
    ) -> None:
        self._draw_button("clear", "Clear path", active=False)
        self._draw_button("reset", "Reset static grid", active=False)
        self._draw_button("toggle_diag", "Toggle diagonal", active=False)
        self._draw_button("robot", "Start/Stop robot", active=False)
        if include_random_walls:
            self._draw_button(
                "random_walls",
                "Paint random walls",
                active=False,
            )

    def _draw_stats_panel(
        self,
        current_algorithm: Optional[str],
        stats: dict[str, float | int | str | None],
    ) -> None:
        lines = [
            f"Algorithm: {current_algorithm or 'None'}",
            f"Visited: {int(stats.get('visited', 0) or 0)}",
            f"Path length: {int(stats.get('path_length', 0) or 0)}",
            f"Replans: {int(stats.get('replanning_operations', 0) or 0)}",
            f"Elapsed: {float(stats.get('elapsed_time', 0) or 0):.1f}s",
            f"Robot: {stats.get('robot_state', 'Idle')}",
            f"Obstacles: {int(stats.get('obstacle_count', 0) or 0)}",
        ]
        if stats.get("total_cost") is not None:
            lines.append(
                f"Total cost: {float(stats['total_cost']):.2f}"
            )

        rect = pygame.Rect(
            self.grid_width + 16,
            98,
            self.sidebar_width - 32,
            280,
        )
        self._draw_panel_background(rect, "Live Metrics")
        y = rect.top + 30
        for line in lines:
            surf = self.font_small.render(line, True, (220, 220, 220))
            self.screen.blit(surf, (rect.left + 12, y))
            y += 24

        comparison_rect = pygame.Rect(
            self.grid_width + 16,
            390,
            self.sidebar_width - 32,
            150,
        )
        self._draw_panel_background(
            comparison_rect,
            "Algorithm Comparison",
        )
        comparison_lines = (
            "A* - Baseline weighted search",
            "Repeated A* - Full replanning",
            "D* Lite - Incremental replanning",
        )
        y = comparison_rect.top + 30
        for line in comparison_lines:
            active = line.startswith(str(current_algorithm or ""))
            surf = self.font_small.render(
                line,
                True,
                (100, 220, 150) if active else (190, 190, 190),
            )
            self.screen.blit(
                surf,
                (comparison_rect.left + 12, y),
            )
            y += 24

    def _draw_legend(self) -> None:
        items = (
            ("Start", (0, 200, 50)),
            ("End", (200, 0, 50)),
            ("Wall", (30, 30, 30)),
            ("Dynamic", (255, 140, 0)),
            ("Robot", (100, 180, 255)),
        )
        rect = pygame.Rect(10, self.window_height - 42, 390, 32)
        pygame.draw.rect(
            self.screen,
            (24, 24, 24),
            rect,
            border_radius=8,
        )
        x = rect.left + 10
        for label, color in items:
            pygame.draw.rect(
                self.screen,
                color,
                pygame.Rect(x, rect.top + 9, 12, 12),
                border_radius=3,
            )
            text = self.font_small.render(
                label,
                True,
                (220, 220, 220),
            )
            self.screen.blit(text, (x + 16, rect.top + 7))
            x += 72

    def _draw_panel(
        self,
        title: str,
        button_range: tuple[str, str],
    ) -> None:
        first = self.buttons[button_range[0]]
        last = self.buttons[button_range[1]]
        rect = pygame.Rect(
            first.left - 8,
            first.top - 26,
            first.width + 16,
            (last.bottom - first.top) + 34,
        )
        self._draw_panel_background(rect, title)

    def _draw_panel_background(
        self,
        rect: pygame.Rect,
        title: str,
    ) -> None:
        pygame.draw.rect(
            self.screen,
            (32, 32, 32),
            rect,
            border_radius=10,
        )
        pygame.draw.rect(
            self.screen,
            (90, 90, 90),
            rect,
            1,
            border_radius=10,
        )
        label = self.font_small.render(title, True, (190, 190, 190))
        label_bg = pygame.Rect(
            rect.left + 10,
            rect.top + 4,
            label.get_width() + 8,
            18,
        )
        pygame.draw.rect(
            self.screen,
            (24, 24, 24),
            label_bg,
            border_radius=6,
        )
        self.screen.blit(
            label,
            (label_bg.left + 4, label_bg.top + 2),
        )

    def _draw_button(
        self,
        button_id: str,
        label: str,
        active: bool,
    ) -> None:
        rect = self.buttons[button_id]
        if rect.top >= self.window_height - 48:
            return

        if active:
            bg = (80, 170, 110)
            border = (220, 255, 220)
        else:
            bg = (60, 60, 60)
            border = (140, 140, 140)

        pygame.draw.rect(
            self.screen,
            bg,
            rect,
            border_radius=8,
        )
        pygame.draw.rect(
            self.screen,
            border,
            rect,
            1,
            border_radius=8,
        )
        font = self.font
        if font.size(label)[0] > rect.width - 12:
            font = self.font_small
        text = self._fit_text(
            label,
            rect.width - 12,
            font,
        )
        self.screen.blit(text, text.get_rect(center=rect.center))

    def draw_weights(self) -> None:
        for row in self.grid.nodes:
            for node in row:
                if (
                    not node.is_wall
                    and not node.is_start
                    and not node.is_end
                    and node.weight > 1
                ):
                    surf = self.font_small.render(
                        str(node.weight),
                        True,
                        (255, 255, 255),
                    )
                    self.screen.blit(
                        surf,
                        surf.get_rect(center=node.rect.center),
                    )

    def _draw_dynamic_obstacles(self) -> None:
        for row, col in self.grid.dynamic_blocked_positions:
            node = self.grid.get_node(row, col)
            if node is None or node.is_wall or node.is_start or node.is_end:
                continue
            pygame.draw.rect(
                self.screen,
                COLOR_DYNAMIC_OBSTACLE,
                node.rect,
                border_radius=max(2, node.rect.width // 6),
            )

    def _draw_hover_outline(self) -> None:
        if self.hovered_node is None:
            return
        node = self.hovered_node
        pygame.draw.rect(
            self.screen,
            (245, 245, 245),
            node.rect,
            2,
        )

    def _draw_robot_trail(self) -> None:
        trail = getattr(self.grid, "_robot_trail", [])
        for index, (row, col) in enumerate(trail):
            node = self.grid.get_node(row, col)
            if node is None:
                continue
            alpha = max(30, int(180 * (index + 1) / max(1, len(trail))))
            trail_surface = pygame.Surface(
                node.rect.size,
                pygame.SRCALPHA,
            )
            trail_surface.fill(
                (100, 180, 255, alpha),
            )
            self.screen.blit(
                trail_surface,
                node.rect,
            )

    def _draw_robot(self) -> None:
        position = getattr(self.grid, "_robot_position", None)
        if position is None:
            return
        row, col = position
        node = self.grid.get_node(row, col)
        if node is None:
            return

        inset = max(3, node.rect.width // 5)
        rect = node.rect.inflate(-inset, -inset)
        pygame.draw.circle(
            self.screen,
            COLOR_ROBOT,
            rect.center,
            max(3, min(rect.width, rect.height) // 2),
        )

    def _draw_tooltip(self) -> None:
        if self.hovered_button is None:
            return
        tooltips = {
            "mode_start": "Place the START cell",
            "mode_end": "Place the END cell",
            "mode_paint": "Draw static walls",
            "mode_delete": "Delete a grid cell",
            "pause_environment": "Pause or resume moving obstacles",
            "reset_environment": "Reset dynamic obstacle positions",
            "clear_environment": "Remove every dynamic obstacle",
            "add_obstacle": "Add a random dynamic obstacle",
            "remove_obstacle": "Remove the newest dynamic obstacle",
            "speed_down": "Decrease obstacle movement interval",
            "speed_up": "Increase obstacle movement interval",
            "clear": "Clear path visualization",
            "reset": "Reset static Grid state",
            "toggle_diag": "Enable or disable diagonal movement",
            "robot": "Start or stop robot movement",
            "random_walls": "Add random static walls to free cells",
        }
        text = tooltips.get(self.hovered_button)
        if text is None:
            return
        surf = self.font_small.render(text, True, (245, 245, 245))
        rect = surf.get_rect()
        rect.topleft = (
            self.grid_width + 12,
            self.window_height - 78,
        )
        pygame.draw.rect(
            self.screen,
            (48, 48, 48),
            rect.inflate(12, 8),
            border_radius=6,
        )
        self.screen.blit(surf, rect)
