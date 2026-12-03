
import unittest

from environment.dynamic_obstacle import DynamicObstacle


class TestDynamicObstacle(unittest.TestCase):

    def test_initial_position(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)]
        )

        self.assertEqual(obstacle.position, (1, 1))

    def test_move_to_next_position(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)],
            move_interval=1.0
        )

        moved = obstacle.advance(1.0)

        self.assertTrue(moved)
        self.assertEqual(obstacle.position, (1, 2))

    def test_reverse_at_path_endpoint(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)],
            move_interval=1.0
        )

        obstacle.advance(1.0)
        obstacle.advance(1.0)

        self.assertEqual(obstacle.position, (1, 3))

        obstacle.advance(1.0)

        self.assertEqual(obstacle.position, (1, 2))

    def test_reset(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2), (1, 3)]
        )

        obstacle.advance(1.0)
        obstacle.reset()

        self.assertEqual(obstacle.position, (1, 1))
        self.assertEqual(obstacle.path_index, 0)

    def test_inactive_obstacle_does_not_move(self):
        obstacle = DynamicObstacle(
            obstacle_id=1,
            path=[(1, 1), (1, 2)]
        )

        obstacle.active = False

        moved = obstacle.advance(1.0)

        self.assertFalse(moved)
        self.assertEqual(obstacle.position, (1, 1))


if __name__ == "__main__":
    unittest.main()