"""Run and export reproducible dynamic pathfinding experiments."""

from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path
from typing import Callable, Iterable, List

from core.algorithms.astar import astar
from core.algorithms.d_star_lite import DStarLite
from core.algorithms.repeated_astar import RepeatedAStar
from core.grid import Grid
from core.node import Node
from environment.dynamic_obstacle import DynamicObstacle
from environment.environment_manager import EnvironmentManager


ALGORITHMS = ("A*", "Repeated A*", "D* Lite")


def no_draw() -> None:
    pass


def create_scenario(
    seed: int,
    rows: int,
    cols: int,
    obstacle_density: float,
    obstacle_count: int,
) -> tuple[Grid, EnvironmentManager, Node, Node]:
    random.seed(seed)
    grid = Grid(rows, cols, cols * 20, rows * 20)
    start = grid.get_node(0, 0)
    end = grid.get_node(rows - 1, cols - 1)
    grid.set_start(start)
    grid.set_end(end)

    wall_count = int(rows * cols * obstacle_density)
    candidates = [
        (row, col)
        for row in range(rows)
        for col in range(cols)
        if (row, col) not in {(0, 0), (rows - 1, cols - 1)}
    ]
    random.shuffle(candidates)

    for row, col in candidates[:wall_count]:
        grid.get_node(row, col).make_wall()

    environment = EnvironmentManager(grid)
    for obstacle_id in range(1, obstacle_count + 1):
        possible_starts = [
            (row, col)
            for row in range(rows)
            for col in range(cols)
            if not grid.is_cell_blocked(row, col)
            and (row, col) not in {(0, 0), (rows - 1, cols - 1)}
        ]
        random.shuffle(possible_starts)

        for row, col in possible_starts:
            vertical = random.choice((True, False))
            if vertical:
                path = [
                    (candidate_row, col)
                    for candidate_row in range(
                        max(0, row - 2),
                        min(rows, row + 3),
                    )
                ]
            else:
                path = [
                    (row, candidate_col)
                    for candidate_col in range(
                        max(0, col - 2),
                        min(cols, col + 3),
                    )
                ]

            if len(path) >= 2:
                valid = all(
                    grid.in_bounds(position_row, position_col)
                    and not grid.get_node(
                        position_row,
                        position_col,
                    ).is_wall
                    and (position_row, position_col)
                    not in {(0, 0), (rows - 1, cols - 1)}
                    for position_row, position_col in path
                )
                if valid:
                    try:
                        obstacle = DynamicObstacle(
                            obstacle_id=obstacle_id,
                            path=path,
                            move_interval=random.choice((1.0, 1.5, 2.0)),
                        )
                        environment.add_obstacle(obstacle)
                        break
                    except ValueError:
                        continue

    return grid, environment, start, end


def movement_cost(
    current: Node,
    neighbor: Node,
    allow_diagonal: bool,
) -> float:
    diagonal = (
        abs(current.row - neighbor.row) == 1
        and abs(current.col - neighbor.col) == 1
    )
    distance = 1.41421356237 if diagonal and allow_diagonal else 1.0
    return distance * max(1, neighbor.weight)


def path_cost(
    path: List[Node],
    allow_diagonal: bool,
) -> float:
    if len(path) < 2:
        return 0.0

    return sum(
        movement_cost(path[index], path[index + 1], allow_diagonal)
        for index in range(len(path) - 1)
    )


def reconstruct_path(
    grid: Grid,
    start: Node,
    end: Node,
    allow_diagonal: bool,
) -> List[Node]:
    path = [end]
    current = end

    while current is not start:
        predecessors = [
            neighbor
            for neighbor in grid.get_neighbors(
                current,
                allow_diagonal=allow_diagonal,
            )
            if neighbor.g_cost < current.g_cost
        ]
        if not predecessors:
            return []

        current = min(predecessors, key=lambda node: node.g_cost)
        path.append(current)

    path.reverse()
    return path


def run_scenario(
    algorithm_name: str,
    seed: int,
    rows: int,
    cols: int,
    obstacle_density: float,
    obstacle_count: int,
    simulation_steps: int,
    allow_diagonal: bool = False,
) -> dict[str, int | float | str]:
    grid, environment, start, end = create_scenario(
        seed,
        rows,
        cols,
        obstacle_density,
        obstacle_count,
    )

    started = time.perf_counter()
    replanning_operations = 0
    expanded_nodes = 0
    total_cost = 0.0
    path_length = 0
    success = False

    found, stats = astar(
        grid,
        start,
        end,
        no_draw,
        allow_diagonal,
    )
    expanded_nodes += int(stats["visited"])
    initial_path = reconstruct_path(
        grid,
        start,
        end,
        allow_diagonal,
    ) if found else []

    current = start
    path = initial_path
    repeated_planner = RepeatedAStar(grid, allow_diagonal)
    dstar_planner = DStarLite(grid, allow_diagonal)
    dstar_planner.initialize(start, end)

    for _ in range(simulation_steps):
        previous = current
        old_positions = environment.get_blocked_positions()
        environment.update(1.0)
        new_positions = environment.get_blocked_positions()
        changed = old_positions.symmetric_difference(new_positions)

        if algorithm_name == "Repeated A*":
            if len(path) > 1:
                next_node = path[1]
                if grid.is_cell_blocked(next_node.row, next_node.col):
                    replanned, replanning_stats, replanned_path = (
                        repeated_planner.plan(
                            current,
                            end,
                            no_draw,
                        )
                    )
                    replanning_operations += 1
                    expanded_nodes += int(replanning_stats["visited"])
                    if not replanned:
                        break
                    path = replanned_path

        elif algorithm_name == "D* Lite":
            dstar_planner.update_changed_cells(changed)
            path = dstar_planner.get_path()
            replanning_operations = dstar_planner.replanning_operations
            expanded_nodes = dstar_planner.expanded_nodes

        if len(path) > 1:
            next_node = path[1]
            if grid.is_cell_blocked(next_node.row, next_node.col):
                if algorithm_name == "A*":
                    break
                continue

            current = next_node
            path = path[1:]
            path_length += 1
            total_cost += movement_cost(
                previous,
                next_node,
                allow_diagonal,
            )

        if current is end:
            success = True
            break
    elapsed = time.perf_counter() - started

    return {
        "algorithm": algorithm_name,
        "seed": seed,
        "rows": rows,
        "cols": cols,
        "obstacle_density": obstacle_density,
        "obstacle_count": obstacle_count,
        "path_length": path_length,
        "total_cost": round(total_cost, 6),
        "expanded_nodes": expanded_nodes,
        "replanning_operations": replanning_operations,
        "computation_time_seconds": round(elapsed, 6),
        "success": int(success),
    }


def run_experiments(
    seeds: Iterable[int],
    rows: int,
    cols: int,
    obstacle_density: float,
    obstacle_count: int,
    simulation_steps: int,
    allow_diagonal: bool = False,
) -> List[dict[str, int | float | str]]:
    results: List[dict[str, int | float | str]] = []

    for seed in seeds:
        for algorithm_name in ALGORITHMS:
            results.append(
                run_scenario(
                    algorithm_name,
                    seed,
                    rows,
                    cols,
                    obstacle_density,
                    obstacle_count,
                    simulation_steps,
                    allow_diagonal,
                )
            )

    return results


def write_csv(
    results: Iterable[dict[str, int | float | str]],
    output_path: Path,
) -> None:
    result_list = list(results)
    if not result_list:
        return

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(result_list[0].keys()),
        )
        writer.writeheader()
        writer.writerows(result_list)


def summarize(
    results: Iterable[dict[str, int | float | str]],
) -> dict[str, dict[str, float]]:
    grouped: dict[str, List[dict[str, int | float | str]]] = {}
    for result in results:
        grouped.setdefault(str(result["algorithm"]), []).append(result)

    summary: dict[str, dict[str, float]] = {}
    for algorithm_name, rows in grouped.items():
        count = len(rows)
        summary[algorithm_name] = {
            "success_rate": sum(int(row["success"]) for row in rows) / count,
            "average_path_length": sum(
                int(row["path_length"]) for row in rows
            ) / count,
            "average_total_cost": sum(
                float(row["total_cost"]) for row in rows
            ) / count,
            "average_expanded_nodes": sum(
                int(row["expanded_nodes"]) for row in rows
            ) / count,
            "average_replanning_operations": sum(
                int(row["replanning_operations"]) for row in rows
            ) / count,
            "average_computation_time_seconds": sum(
                float(row["computation_time_seconds"]) for row in rows
            ) / count,
        }

    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run dynamic pathfinding comparison experiments.",
    )
    parser.add_argument("--runs", type=int, default=10)
    parser.add_argument("--rows", type=int, default=20)
    parser.add_argument("--cols", type=int, default=20)
    parser.add_argument("--wall-density", type=float, default=0.10)
    parser.add_argument("--obstacles", type=int, default=8)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--seed", type=int, default=2707)
    parser.add_argument("--diagonal", action="store_true")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("experiments/results.csv"),
    )
    args = parser.parse_args()

    seeds = range(args.seed, args.seed + args.runs)
    results = run_experiments(
        seeds,
        args.rows,
        args.cols,
        args.wall_density,
        args.obstacles,
        args.steps,
        args.diagonal,
    )
    write_csv(results, args.output)

    for algorithm_name, metrics in summarize(results).items():
        print(
            algorithm_name,
            ", ".join(
                f"{name}={value:.4f}"
                for name, value in metrics.items()
            ),
        )
    print(f"CSV: {args.output.resolve()}")


if __name__ == "__main__":
    main()
