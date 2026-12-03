import unittest

from core.grid import Grid
from simulation.robot import Robot


class TestRobot(unittest.TestCase):

    def setUp(self):
        self.grid = Grid(5, 5, 500, 500)
        self.robot = Robot(self.grid, move_interval=0.5)

    def test_set_position(self):
        self.robot.set_position(1, 1)

        self.assertEqual(self.robot.position, (1, 1))

    def test_reject_blocked_position(self):
        self.grid.get_node(1, 1).make_wall()

        with self.assertRaises(ValueError):
            self.robot.set_position(1, 1)

    def test_move_along_path(self):
        path = [
            self.grid.get_node(1, 1),
            self.grid.get_node(1, 2),
            self.grid.get_node(1, 3),
        ]
        self.robot.set_path(path)
        self.robot.start()

        self.assertTrue(self.robot.update(0.5))
        self.assertEqual(self.robot.position, (1, 2))

        self.assertTrue(self.robot.update(0.5))
        self.assertEqual(self.robot.position, (1, 3))
        self.assertTrue(self.robot.success)

    def test_blocked_next_step_stops_robot(self):
        path = [
            self.grid.get_node(1, 1),
            self.grid.get_node(1, 2),
        ]
        self.robot.set_path(path)
        self.robot.start()
        self.grid.get_node(1, 2).make_wall()

        self.assertFalse(self.robot.move_one_step())
        self.assertFalse(self.robot.moving)

    def test_reset_robot(self):
        path = [
            self.grid.get_node(1, 1),
            self.grid.get_node(1, 2),
        ]
        self.robot.set_path(path)
        self.robot.start()
        self.robot.reset()

        self.assertIsNone(self.robot.position)
        self.assertEqual(self.robot.path, [])
        self.assertFalse(self.robot.moving)


if __name__ == "__main__":
    unittest.main()
