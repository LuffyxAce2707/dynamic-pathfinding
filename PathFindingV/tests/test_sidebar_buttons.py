import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from ui.app import PathfindingApp


class TestSidebarButtons(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.screen = pygame.display.set_mode((1000, 700))
        self.app = PathfindingApp(self.screen)

    def click(self, button_id: str) -> None:
        rect = self.app.renderer.buttons[button_id]
        event = pygame.event.Event(
            pygame.MOUSEBUTTONDOWN,
            {
                "pos": rect.center,
                "button": 1,
            },
        )
        self.app.event_handler.handle_event(event)

    def test_algorithm_button_is_not_intercepted_by_mode_button(self):
        self.app.grid.set_start(self.app.grid.get_node(0, 0))
        self.app.grid.set_end(self.app.grid.get_node(34, 36))
        self.app.renderer.set_sidebar_tab("Algorithms")

        button_id = self.app.renderer.get_button_at_pos(
            self.app.renderer.buttons["algo_bfs"].center
        )

        self.assertEqual(button_id, "algo_bfs")
        self.click("algo_bfs")
        self.assertEqual(self.app.current_algorithm_name, "BFS")

    def test_all_algorithm_buttons_resolve_unique_controls(self):
        self.app.grid.set_start(self.app.grid.get_node(0, 0))
        self.app.grid.set_end(self.app.grid.get_node(34, 36))
        self.app.renderer.set_sidebar_tab("Algorithms")

        for button_id in (
            "algo_bfs",
            "algo_dfs",
            "algo_dijkstra",
            "algo_astar",
            "algo_repeated_astar",
            "algo_d_star_lite",
        ):
            with self.subTest(button_id=button_id):
                rect = self.app.renderer.buttons[button_id]
                resolved = self.app.renderer.get_button_at_pos(rect.center)
                self.assertEqual(resolved, button_id)

    def test_environment_controls_resolve_when_tab_is_active(self):
        self.app.renderer.set_sidebar_tab("Environment")

        for button_id in (
            "pause_environment",
            "reset_environment",
            "clear_environment",
            "add_obstacle",
            "remove_obstacle",
            "speed_down",
            "speed_up",
        ):
            with self.subTest(button_id=button_id):
                rect = self.app.renderer.buttons[button_id]
                resolved = self.app.renderer.get_button_at_pos(rect.center)
                self.assertEqual(resolved, button_id)

    def test_environment_pause_button_changes_state(self):
        self.app.renderer.set_sidebar_tab("Environment")

        self.click("pause_environment")

        self.assertTrue(self.app.environment_paused)
        self.assertIn("paused", self.app.status_text)

    def test_random_wall_button_preserves_special_and_dynamic_cells(self):
        start = self.app.grid.get_node(0, 0)
        end = self.app.grid.get_node(34, 36)
        self.app.grid.set_start(start)
        self.app.grid.set_end(end)
        dynamic_positions = set(
            self.app.grid.dynamic_blocked_positions
        )

        self.click("random_walls")

        wall_positions = {
            (node.row, node.col)
            for row in self.app.grid.nodes
            for node in row
            if node.is_wall
        }
        self.assertTrue(wall_positions)
        self.assertNotIn((start.row, start.col), wall_positions)
        self.assertNotIn((end.row, end.col), wall_positions)
        self.assertTrue(wall_positions.isdisjoint(dynamic_positions))
        self.assertIn("random static walls", self.app.status_text)


if __name__ == "__main__":
    unittest.main()
