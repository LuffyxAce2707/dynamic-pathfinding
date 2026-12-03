# Dynamic Pathfinding – Project Progress

## 1. Project Overview

**Project:** Dynamic Pathfinding Simulator  
**Repository:** https://github.com/LuffyxAce2707/PathFindingV  
**Language:** Python 3.13  
**GUI:** Pygame  
**Development environment:** VS Code

### Research direction

Mở rộng chương trình tìm đường ban đầu để giải quyết bài toán tìm đường trong môi trường động, nơi chướng ngại vật có thể di chuyển hoặc xuất hiện/thay đổi trong quá trình robot di chuyển.

### Main objectives

- Xây dựng môi trường Grid có static và dynamic obstacles.
- Mô phỏng robot di chuyển trên Grid.
- Cho phép môi trường thay đổi trong quá trình tìm đường.
- Nghiên cứu và triển khai các thuật toán dynamic pathfinding.
- So sánh hiệu quả giữa các thuật toán trong môi trường động.

---

## 2. Technology and Architecture

### Current project structure

```text
PathFindingV/
├── config/
│   └── settings.py
├── core/
│   ├── algorithms/
│   │   ├── astar.py
│   │   ├── bfs.py
│   │   ├── dfs.py
│   │   └── dijkstra.py
│   ├── grid.py
│   └── node.py
├── environment/
│   ├── __init__.py
│   ├── dynamic_obstacle.py
│   └── environment_manager.py
├── ui/
│   ├── app.py
│   ├── events.py
│   └── renderer.py
├── tests/
│   ├── test_dynamic_obstacle.py
│   ├── test_environment_manager.py
│   ├── test_dynamic_grid.py
│   └── test_pathfinding.py
└── main.py
```

Some planned modules have not been implemented yet.

---

## 3. Completed Work

### Step 1 – Static Pathfinding

Existing algorithms:

- BFS
- DFS
- Dijkstra
- A*

Existing features:

- Grid visualization using Pygame.
- Start and End node placement.
- Static wall drawing and deletion.
- Search process visualization.
- Diagonal movement option.
- Weighted terrain support.

### Important implementation decisions

- `Node.is_wall` represents static obstacles only.
- `Node.weight = 1` means normal movement cost.
- `Node.weight > 1` represents more expensive terrain.
- BFS and DFS ignore terrain weights.
- Dijkstra and A* account for movement costs.
- Diagonal movement costs `sqrt(2)`.
- Diagonal corner cutting is prohibited.
- Start and End nodes cannot become walls.

### Step 2.1 – DynamicObstacle

File: `environment/dynamic_obstacle.py`

Implemented:

- Dynamic obstacle with a predefined path.
- Position represented by `(row, col)`.
- Configurable `move_interval`.
- Forward and backward movement.
- Direction reversal at path endpoints.
- Active/inactive state.
- Reset functionality.

**Tests:** 5 passed.

### Step 2.2 – EnvironmentManager

File: `environment/environment_manager.py`

Implemented:

- Add and remove obstacles.
- Manage multiple obstacles.
- Validate obstacle paths.
- Reject obstacles on static walls and Start/End cells.
- Reject out-of-grid positions.
- Prevent collisions with other active obstacles.
- Update obstacle positions.
- Retrieve currently blocked positions.
- Reset all obstacles.
- Preserve static wall state.

**Tests:** 8 passed.

### Step 2.3 – Dynamic Grid Integration

File: `core/grid.py`

Implemented:

- `dynamic_blocked_positions`
- `set_dynamic_blocked_positions()`
- `is_dynamic_blocked()`
- `is_cell_blocked()`
- Updated `get_neighbors()`.

`EnvironmentManager` now synchronizes obstacle positions with Grid after:

- Adding an obstacle.
- Removing an obstacle.
- Updating the environment.
- Resetting the environment.

All four existing pathfinding algorithms can use dynamic obstacle information through `Grid.get_neighbors()` without requiring separate obstacle-checking logic in each algorithm.

Additional improvements:

- Dynamic obstacles block destination cells.
- Dynamic obstacles block diagonal corner movement.
- Static walls and dynamic obstacles remain independent.
- Removing a dynamic obstacle restores access to its cell unless a static wall exists there.

**Tests:** 6 passed.

---

## 4. Current Testing Status

| Test module | Tests | Status |
|---|---:|---|
| `test_dynamic_obstacle.py` | 5 | Passed |
| `test_environment_manager.py` | 8 | Passed |
| `test_dynamic_grid.py` | 6 | Passed |
| `test_dynamic_obstacle_visualization.py` | 2 | Passed |
| `test_robot.py` | 5 | Passed |
| `test_simulation_manager.py` | 6 | Passed |
| Dynamic algorithm additions in `test_pathfinding.py` | 4 | Passed |
| **New dynamic environment and simulation tests** | **36** | **Passed** |

The complete test suite is confirmed after dynamic obstacle visualization:

```powershell
py -3.13 -m unittest discover -s tests -v
```

---

## 5. Next Development Steps

### Step 2.4 – Visualize Dynamic Obstacles

**Status: Completed**

Files to inspect and modify:

- `ui/renderer.py`
- `ui/app.py`

Objectives:

1. Display dynamic obstacles on the Pygame Grid.
2. Use a distinct color from static walls.
3. Update obstacle positions visually as they move.
4. Ensure obstacle rendering does not modify `Node.is_wall`.
5. Keep the existing UI and static pathfinding functionality working.

Suggested visual distinction:

- Static walls: existing wall color.
- Dynamic obstacles: distinct color, such as orange or red.
- Start and End: retain existing colors.

Implemented:

- `EnvironmentManager` is integrated into `PathfindingApp`.
- Dynamic obstacle positions are updated once per frame.
- The Pygame renderer overlays dynamic obstacles in orange.
- Rendering is independent of `Node.is_wall`.
- Start, End, and static wall colors retain rendering priority.
- Reset grid also restores dynamic obstacles to their initial positions.
- Demo obstacles provide visible movement during application use.

### Step 2.5 – Robot Simulation

**Status: Completed**

Planned files:

```text
simulation/
├── __init__.py
├── robot.py
└── simulation_manager.py
```

Objectives:

- Create a robot with a current Grid position.
- Move the robot along a calculated path.
- Prevent movement into blocked cells.
- Track robot position and movement state.
- Visualize robot movement in Pygame.

Implemented:

- `Robot` tracks position, path, movement interval, and success state.
- `SimulationManager` calculates A* routes and advances the robot by timed steps.
- Dynamic and static blocked cells prevent robot movement.
- The Pygame renderer draws the robot on the Grid.
- The sidebar robot button starts or stops the simulation.

### Step 2.6 – Dynamic Replanning

**Status: Completed**

Objectives:

- Detect when a dynamic obstacle blocks the current path.
- Recalculate a path when necessary.
- Allow the robot to continue moving.
- Compare static planning with dynamic replanning.

Implemented:

- `SimulationManager` checks the next planned robot step for static or dynamic blocks.
- It replans the route from the robot's current position to the goal.
- Replanning operations are tracked for later experiments.
- The robot stops when no valid route remains.

### Step 3 – Dynamic Pathfinding Algorithms

**Status: Completed**

Algorithms to investigate and implement:

1. Repeated A*
2. D* Lite

Keep BFS, DFS, Dijkstra and A* as baseline algorithms.

D* Lite is particularly important because it can reuse previous search information when edge costs or traversability change.

Implemented:

- Repeated A* provides the standard pathfinding interface and tracks replanning operations.
- Repeated A* retains dynamic-search statistics and supports diagonal movement.
- D* Lite maintains g/rhs values and a priority queue for incremental replanning.
- D* Lite replans affected vertices after dynamic or static cell changes.
- Both algorithms are available from the Pygame algorithm panel.

### Step 4 – Experiments and Evaluation

**Status: Completed**

Evaluate algorithms using:

- Path length.
- Total movement cost.
- Number of expanded nodes.
- Number of replanning operations.
- Computation time.
- Robot success rate.
- Performance under different obstacle densities and movement patterns.

Implemented:

- Reproducible experiment runner in `experiments/experiment_runner.py`.
- Seeded static-wall and moving-obstacle scenarios.
- CSV export with path length, movement cost, expanded nodes, replanning operations, computation time, and success.
- Aggregate summaries for A*, Repeated A*, and D* Lite.
- Experiment runner unit tests for reproducibility and CSV output.

### Step 5 – Interface Upgrade

**Status: Completed**

Implemented:

- Tabbed sidebar with Modes, Algorithms, Environment, and Stats panels.
- Fixed status bar and hover tooltips.
- Grid hover highlighting and keyboard shortcuts.
- Dynamic obstacle pause, reset, clear, add, remove, and speed controls.
- Separate static Grid reset and dynamic environment reset actions.
- Live metrics for replanning operations, elapsed time, robot state, obstacle count, and search statistics.
- Algorithm comparison panel for A*, Repeated A*, and D* Lite.
- Robot movement trail and a compact Grid legend.

### Step 6 – Responsive Interface

**Status: Completed**

Implemented:

- Resizable Pygame window with `VIDEORESIZE` handling.
- Dynamic sidebar and Grid boundaries after resizing.
- Grid state, walls, weights, Start, and End preserved during resize.
- Responsive button heights and tab widths.
- Text fitting and ellipsis instead of oversized labels.
- Verified Environment controls and sidebar tab actions.

### Step 7 – Sidebar Button Hit-Testing Fix

**Status: Completed**

Fixed:

- Tab-aware sidebar hit-testing prevents hidden Mode controls from intercepting Algorithm buttons.
- BFS, DFS, Dijkstra, A*, Repeated A*, and D* Lite now resolve their own button rectangles.
- Environment controls are isolated to the active Environment tab.
- Added synthetic Pygame clicks for all Algorithm and Environment controls.

### Step 8 – Random Obstacle Fallback

**Status: Completed**

Implemented:

- If a painted static wall blocks an obstacle's predefined next step, the obstacle switches to random adjacent movement.
- Random moves avoid walls, Start/End cells, and other active obstacles.
- The obstacle stays in place if there is no legal neighboring cell.
- Reset returns the obstacle to its original path and movement mode.
- Added tests for wall avoidance, fallback movement, and reset behavior.

### Step 9 – Random Static Walls

**Status: Completed**

Implemented:

- Added a Modes-tab control to paint a random set of static walls.
- By default, paints 12% of currently available cells.
- Preserves existing walls, Start/End cells, and dynamic obstacle cells.
- Reports the number of walls added in the status bar.

---

## 6. Important Design Principles

Keep these rules throughout implementation:

1. Never use `Node.is_wall` to represent dynamic obstacles.
2. Dynamic obstacle positions must be managed separately.
3. Grid is responsible for determining whether cells are traversable.
4. Pathfinding algorithms should use `Grid.get_neighbors()`.
5. Avoid rewriting the existing Pygame application.
6. Preserve the current static pathfinding functionality.
7. Add tests for every major new feature.
8. Keep the simulation loop responsive; avoid long blocking algorithm execution during robot movement.

---

## 7. Immediate Next Task

The implementation milestones are complete. Run a full experiment matrix and analyze the generated CSV before writing the research report.

Before modifying code, inspect the current versions of:

```text
core/algorithms/repeated_astar.py
core/algorithms/d_star_lite.py
```

Recommended next action:

```powershell
py -3.13 -m experiments.experiment_runner --runs 30 --rows 20 --cols 20 --wall-density 0.10 --obstacles 12 --steps 300 --output experiments/results.csv
```

Then compare grouped averages and success rates across obstacle densities and movement patterns.

---

## 8. How to Run the Project

Run the Pygame application:

```powershell
py -3.13 main.py
```

Run all unit tests:

```powershell
py -3.13 -m unittest discover -s tests -v
```

Run individual test modules:

```powershell
py -3.13 -m unittest tests.test_dynamic_obstacle -v

py -3.13 -m unittest tests.test_environment_manager -v

py -3.13 -m unittest tests.test_dynamic_grid -v
```

Run experiments:

```powershell
py -3.13 -m experiments.experiment_runner --runs 30 --rows 20 --cols 20 --wall-density 0.10 --obstacles 12 --steps 300 --output experiments/results.csv
```

---

## 9. Context for Continuing Development

The next assistant/developer should continue from the existing implementation rather than rebuilding the project.

**Current milestone:** Dynamic obstacle model, environment management, Grid integration, Pygame visualization, robot movement, dynamic replanning, Repeated A*, D* Lite, reproducible experiments, responsive interface, tab-aware sidebar buttons, random obstacle fallback, and random static wall painting are implemented. All 52 tests in the complete suite pass.

**Next milestone:** Implement reproducible experiments and collect algorithm performance metrics.

The immediate next action is to inspect `ui/renderer.py`, `ui/app.py`, and `ui/events.py` before making changes.