
import unittest

from core.grid import Grid
from core.algorithms.bfs import bfs
from core.algorithms.dfs import dfs
from core.algorithms.dijkstra import dijkstra
from core.algorithms.astar import astar
from core.algorithms.repeated_astar import repeated_astar
from core.algorithms.d_star_lite import DStarLite


def no_draw():
    pass


class TestPathFinding(unittest.TestCase):

    def create_grid(self, rows=5, cols=5):
        grid = Grid(rows, cols, 500, 500)
        start = grid.get_node(0, 0)
        end = grid.get_node(rows - 1, cols - 1)

        grid.set_start(start)
        grid.set_end(end)

        return grid, start, end

    def test_all_algorithms_find_path(self):
        algorithms = [bfs, dfs, dijkstra, astar, repeated_astar]

        for algorithm in algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                grid, start, end = self.create_grid()

                found, stats = algorithm(
                    grid, start, end, no_draw
                )

                self.assertTrue(found)
                self.assertGreater(stats["path_length"], 0)

    def test_all_algorithms_respect_walls(self):
        algorithms = [bfs, dfs, dijkstra, astar, repeated_astar]

        for algorithm in algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                grid = Grid(3, 3, 300, 300)

                start = grid.get_node(1, 0)
                end = grid.get_node(1, 2)

                grid.set_start(start)
                grid.set_end(end)

                # Chặn toàn bộ đường đi qua hàng giữa
                grid.get_node(1, 1).make_wall()

                # Chặn cả đường vòng phía trên và dưới
                grid.get_node(0, 1).make_wall()
                grid.get_node(2, 1).make_wall()

                found, stats = algorithm(
                    grid, start, end, no_draw
                )

                self.assertFalse(found)
                self.assertEqual(stats["path_length"], 0)

    def test_clear_path_preserves_walls_and_weights(self):
        grid, start, end = self.create_grid()

        wall = grid.get_node(2, 2)
        terrain = grid.get_node(2, 3)

        wall.make_wall()
        terrain.weight = 5

        grid.clear_path_only()

        self.assertTrue(wall.is_wall)
        self.assertEqual(terrain.weight, 5)

    def test_dijkstra_and_astar_have_same_cost(self):
        grid1, start1, end1 = self.create_grid(5, 5)
        grid2, start2, end2 = self.create_grid(5, 5)

        # Tạo địa hình có chi phí cao
        for col in range(1, 4):
            grid1.get_node(2, col).weight = 8
            grid2.get_node(2, col).weight = 8

        found_d, stats_d = dijkstra(
            grid1, start1, end1, no_draw
        )

        found_a, stats_a = astar(
            grid2, start2, end2, no_draw
        )

        self.assertTrue(found_d)
        self.assertTrue(found_a)

        self.assertAlmostEqual(
            stats_d["total_cost"],
            stats_a["total_cost"],
            places=5
        )

    def test_diagonal_corner_cutting_is_blocked(self):
        grid = Grid(2, 2, 200, 200)

        start = grid.get_node(0, 0)
        grid.get_node(0, 1).make_wall()

        neighbors = grid.get_neighbors(
            start,
            allow_diagonal=True
        )

        # Không được đi chéo tới (1, 1)
        self.assertNotIn(grid.get_node(1, 1), neighbors)

    def test_d_star_lite_finds_initial_path(self):
        grid, start, end = self.create_grid()
        planner = DStarLite(grid)
        planner.initialize(start, end)

        path = planner.get_path()

        self.assertTrue(path)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], end)

    def test_d_star_lite_replans_after_obstacle_change(self):
        grid, start, end = self.create_grid()
        planner = DStarLite(grid)
        planner.initialize(start, end)

        blocked = grid.get_node(2, 2)
        blocked.make_wall()
        grid.set_dynamic_blocked_positions({(2, 2)})
        planner.update_changed_cells({(2, 2)})

        path = planner.get_path()

        self.assertTrue(path)
        self.assertNotIn(blocked, path)


if __name__ == "__main__":
    unittest.main()