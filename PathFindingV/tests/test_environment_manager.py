
import unittest
from unittest.mock import patch

from core.grid import Grid
from environment.dynamic_obstacle import DynamicObstacle
from environment.environment_manager import EnvironmentManager


class TestEnvironmentManager(unittest.TestCase):

    def setUp(self):
        self.grid = Grid(5, 5, 500, 500)
        self.environment = EnvironmentManager(self.grid)

    def test_add_obstacle(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)]
        )

        self.environment.add_obstacle(obstacle)

        self.assertEqual(
            self.environment.get_blocked_positions(),
            {(1, 1)}
        )

    def test_update_obstacle(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)],
            move_interval=1.0
        )

        self.environment.add_obstacle(obstacle)
        self.environment.update(1.0)

        self.assertEqual(
            self.environment.get_blocked_positions(),
            {(1, 2)}
        )

    def test_remove_obstacle(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)]
        )

        self.environment.add_obstacle(obstacle)

        self.assertTrue(self.environment.remove_obstacle(1))
        self.assertEqual(
            self.environment.get_blocked_positions(),
            set()
        )

    def test_reject_obstacle_on_static_wall(self):
        self.grid.get_node(2, 2).make_wall()

        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(2, 1), (2, 2), (2, 3)]
        )

        with self.assertRaises(ValueError):
            self.environment.add_obstacle(obstacle)

    def test_reject_obstacle_outside_grid(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (5, 5)]
        )

        with self.assertRaises(ValueError):
            self.environment.add_obstacle(obstacle)

    def test_obstacle_cannot_move_into_occupied_cell(self):
        first = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)],
            move_interval=1.0
        )

        second = DynamicObstacle(
            obstacle_id=2,
            path=[(1, 2), (1, 3)],
            move_interval=10.0
        )

        self.environment.add_obstacle(first)
        self.environment.add_obstacle(second)

        # First tries to move into second's current position.
        self.environment.update(1.0)

        self.assertEqual(first.position, (1, 1))
        self.assertEqual(second.position, (1, 2))

    def test_reset_environment(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)],
            move_interval=1.0
        )

        self.environment.add_obstacle(obstacle)
        self.environment.update(1.0)
        self.environment.reset()

        self.assertEqual(obstacle.position, (1, 1))

    def test_static_wall_is_preserved(self):
        wall = self.grid.get_node(3, 3)
        wall.make_wall()

        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)]
        )

        self.environment.add_obstacle(obstacle)
        self.environment.update(1.0)

        self.assertTrue(wall.is_wall)

    def test_obstacle_switches_to_random_walk_when_wall_blocks_path(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(2, 1), (2, 2), (2, 3)],
            move_interval=1.0,
        )
        self.environment.add_obstacle(obstacle)
        self.grid.get_node(2, 2).make_wall()

        with patch(
            "environment.dynamic_obstacle.random.choice",
            side_effect=lambda positions: positions[0],
        ):
            self.environment.update(1.0)

        self.assertTrue(obstacle.random_mode)
        self.assertEqual(obstacle.position, (1, 1))
        self.assertFalse(
            self.grid.get_node(*obstacle.position).is_wall
        )

    def test_random_walking_obstacle_keeps_avoiding_walls(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(2, 1), (2, 2)],
            move_interval=1.0,
            random_mode=True,
            position_override=(2, 1),
        )
        self.environment.add_obstacle(obstacle)
        self.grid.get_node(1, 1).make_wall()
        self.grid.get_node(3, 1).make_wall()
        self.grid.get_node(2, 0).make_wall()

        with patch(
            "environment.dynamic_obstacle.random.choice",
            side_effect=lambda positions: positions[0],
        ):
            self.environment.update(1.0)

        self.assertEqual(obstacle.position, (2, 2))
        self.assertFalse(
            self.grid.get_node(*obstacle.position).is_wall
        )

    def test_reset_restores_original_path_movement(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(2, 1), (2, 2), (2, 3)],
            move_interval=1.0,
        )
        self.environment.add_obstacle(obstacle)
        self.grid.get_node(2, 2).make_wall()

        with patch(
            "environment.dynamic_obstacle.random.choice",
            side_effect=lambda positions: positions[0],
        ):
            self.environment.update(1.0)

        self.environment.reset()

        self.assertFalse(obstacle.random_mode)
        self.assertIsNone(obstacle.position_override)
        self.assertEqual(obstacle.position, (2, 1))


if __name__ == "__main__":
    unittest.main()