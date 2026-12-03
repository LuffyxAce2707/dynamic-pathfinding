import unittest

from core.grid import Grid
from simulation.simulation_manager import SimulationManager


class TestSimulationManager(unittest.TestCase):

    def setUp(self):
        self.grid = Grid(5, 5, 500, 500)
        self.simulation = SimulationManager(self.grid)
        self.start = self.grid.get_node(1, 1)
        self.end = self.grid.get_node(1, 3)
        self.grid.set_start(self.start)
        self.grid.set_end(self.end)

    def test_plan_path(self):
        path = self.simulation.plan_path(self.start, self.end)

        self.assertEqual(path[0], self.start)
        self.assertEqual(path[-1], self.end)
        self.assertGreater(len(path), 1)

    def test_plan_path_avoids_wall(self):
        self.grid.get_node(1, 2).make_wall()

        path = self.simulation.plan_path(
            self.start,
            self.end,
            allow_diagonal=False,
        )

        self.assertTrue(path)
        self.assertNotIn(self.grid.get_node(1, 2), path)

    def test_start_and_stop_simulation(self):
        self.assertTrue(self.simulation.start(self.start, self.end))
        self.assertTrue(self.simulation.running)

        self.simulation.stop()

        self.assertFalse(self.simulation.running)
        self.assertFalse(self.simulation.robot.moving)

    def test_reset_simulation(self):
        self.simulation.start(self.start, self.end)
        self.simulation.reset()

        self.assertFalse(self.simulation.running)
        self.assertIsNone(self.simulation.robot.position)

    def test_replan_when_next_step_is_blocked(self):
        self.assertTrue(self.simulation.start(self.start, self.end))
        next_node = self.grid.get_node(1, 2)
        self.grid.set_dynamic_blocked_positions({
            (next_node.row, next_node.col)
        })

        self.simulation.update(0.1)

        self.assertEqual(self.simulation.replanning_operations, 1)
        self.assertTrue(self.simulation.running)
        self.assertNotIn(
            next_node,
            self.simulation.robot.path,
        )

    def test_stop_when_replanning_finds_no_route(self):
        self.assertTrue(self.simulation.start(self.start, self.end))
        self.grid.set_dynamic_blocked_positions({
            (1, 1),
            (0, 1),
            (1, 0),
            (1, 2),
            (2, 1),
        })

        moved = self.simulation.update(0.1)

        self.assertFalse(moved)
        self.assertFalse(self.simulation.running)


if __name__ == "__main__":
    unittest.main()
