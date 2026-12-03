import csv
import tempfile
import unittest
from pathlib import Path

from experiments.experiment_runner import (
    ALGORITHMS,
    create_scenario,
    run_experiments,
    run_scenario,
    summarize,
    write_csv,
)


class TestExperimentRunner(unittest.TestCase):

    def test_create_scenario_is_reproducible(self):
        first = create_scenario(
            seed=42,
            rows=10,
            cols=10,
            obstacle_density=0.1,
            obstacle_count=3,
        )
        second = create_scenario(
            seed=42,
            rows=10,
            cols=10,
            obstacle_density=0.1,
            obstacle_count=3,
        )

        first_walls = {
            (node.row, node.col)
            for row in first[0]
            for node in row
            if node.is_wall
        }
        second_walls = {
            (node.row, node.col)
            for row in second[0]
            for node in row
            if node.is_wall
        }

        self.assertEqual(first_walls, second_walls)
        self.assertEqual(
            first[1].get_blocked_positions(),
            second[1].get_blocked_positions(),
        )

    def test_run_scenario_returns_required_metrics(self):
        result = run_scenario(
            algorithm_name="Repeated A*",
            seed=7,
            rows=8,
            cols=8,
            obstacle_density=0.05,
            obstacle_count=2,
            simulation_steps=20,
        )

        for metric in (
            "path_length",
            "total_cost",
            "expanded_nodes",
            "replanning_operations",
            "computation_time_seconds",
            "success",
        ):
            self.assertIn(metric, result)

    def test_run_experiments_covers_algorithms(self):
        results = run_experiments(
            seeds=[1, 2],
            rows=8,
            cols=8,
            obstacle_density=0.05,
            obstacle_count=2,
            simulation_steps=20,
        )

        self.assertEqual(len(results), 2 * len(ALGORITHMS))
        summary = summarize(results)
        self.assertEqual(set(summary), set(ALGORITHMS))

    def test_write_csv(self):
        results = run_experiments(
            seeds=[3],
            rows=8,
            cols=8,
            obstacle_density=0.05,
            obstacle_count=2,
            simulation_steps=10,
        )

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "results.csv"
            write_csv(results, output)

            with output.open("r", newline="", encoding="utf-8") as file:
                rows = list(csv.DictReader(file))

            self.assertEqual(len(rows), len(ALGORITHMS))


if __name__ == "__main__":
    unittest.main()
