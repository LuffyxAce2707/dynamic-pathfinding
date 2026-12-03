
import unittest

from core.grid import Grid
from environment.dynamic_obstacle import DynamicObstacle
from environment.environment_manager import EnvironmentManager


class TestDynamicGrid(unittest.TestCase):

    def setUp(self):
        self.grid = Grid(5, 5, 500, 500)
        self.environment = EnvironmentManager(self.grid)

    def test_dynamic_obstacle_blocks_neighbor(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 2)]
        )
        self.environment.add_obstacle(obstacle)

        node = self.grid.get_node(1, 1)
        neighbors = self.grid.get_neighbors(node)

        self.assertNotIn(
            self.grid.get_node(1, 2),
            neighbors
        )

    def test_moving_obstacle_updates_grid(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)],
            move_interval=1.0
        )
        self.environment.add_obstacle(obstacle)

        self.environment.update(1.0)

        self.assertFalse(self.grid.is_dynamic_blocked(1, 1))
        self.assertTrue(self.grid.is_dynamic_blocked(1, 2))

    def test_removed_obstacle_unblocks_cell(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1)]
        )
        self.environment.add_obstacle(obstacle)

        self.environment.remove_obstacle(1)

        self.assertFalse(self.grid.is_dynamic_blocked(1, 1))

    def test_dynamic_obstacle_blocks_diagonal_corner(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 2)]
        )
        self.environment.add_obstacle(obstacle)

        node = self.grid.get_node(1, 1)
        neighbors = self.grid.get_neighbors(
            node,
            allow_diagonal=True
        )

        # Cannot move diagonally to (2, 2)
        # because the side cell (1, 2) is blocked.
        self.assertNotIn(
            self.grid.get_node(2, 2),
            neighbors
        )

    def test_dynamic_obstacle_does_not_modify_static_wall(self):
        wall = self.grid.get_node(2, 2)
        wall.make_wall()

        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)],
            move_interval=1.0
        )
        self.environment.add_obstacle(obstacle)

        self.environment.update(1.0)

        self.assertTrue(wall.is_wall)

    def test_reset_environment_updates_grid(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)],
            move_interval=1.0
        )
        self.environment.add_obstacle(obstacle)

        self.environment.update(1.0)
        self.environment.reset()

        self.assertTrue(self.grid.is_dynamic_blocked(1, 1))
        self.assertFalse(self.grid.is_dynamic_blocked(1, 2))

    def test_resize_preserves_grid_state(self):
        start = self.grid.get_node(1, 1)
        end = self.grid.get_node(3, 3)
        wall = self.grid.get_node(2, 2)
        weighted = self.grid.get_node(2, 3)

        self.grid.set_start(start)
        self.grid.set_end(end)
        wall.make_wall()
        weighted.weight = 4

        self.grid.resize(740, 700)

        resized_start = self.grid.get_node(1, 1)
        resized_end = self.grid.get_node(3, 3)
        resized_wall = self.grid.get_node(2, 2)
        resized_weighted = self.grid.get_node(2, 3)

        self.assertIs(resized_start, self.grid.start_node)
        self.assertIs(resized_end, self.grid.end_node)
        self.assertTrue(resized_wall.is_wall)
        self.assertEqual(resized_weighted.weight, 4)


if __name__ == "__main__":
    unittest.main()