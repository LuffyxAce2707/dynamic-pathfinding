import unittest

import pygame

from config.settings import COLOR_DYNAMIC_OBSTACLE
from core.grid import Grid
from environment.dynamic_obstacle import DynamicObstacle
from environment.environment_manager import EnvironmentManager
from ui.renderer import Renderer


class TestDynamicObstacleVisualization(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.screen = pygame.Surface((740, 700))
        self.grid = Grid(35, 37, 740, 700)
        self.environment = EnvironmentManager(self.grid)
        self.renderer = Renderer(
            self.screen,
            self.grid,
            pygame.font.Font(None, 20),
        )

    def test_dynamic_obstacle_draws_in_distinct_color(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(10, 10)],
        )
        self.environment.add_obstacle(obstacle)

        self.renderer._draw_dynamic_obstacles()

        node = self.grid.get_node(10, 10)
        pixel = self.screen.get_at(node.rect.center)
        self.assertEqual(pixel[:3], COLOR_DYNAMIC_OBSTACLE)
        self.assertFalse(node.is_wall)

    def test_dynamic_obstacle_does_not_cover_start_or_end(self):
        start = self.grid.get_node(10, 10)
        end = self.grid.get_node(10, 11)
        self.grid.set_start(start)
        self.grid.set_end(end)

        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(10, 12)],
        )
        self.environment.add_obstacle(obstacle)

        self.grid.draw(self.screen)
        self.renderer._draw_dynamic_obstacles()

        self.assertEqual(
            self.screen.get_at(start.rect.center),
            pygame.Color(*start.get_color()),
        )
        self.assertEqual(
            self.screen.get_at(end.rect.center),
            pygame.Color(*end.get_color()),
        )


if __name__ == "__main__":
    unittest.main()
