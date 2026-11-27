"""
Step-by-step generator implementations of pathfinding algorithms.
Each algorithm yields control after each step for visualization.
"""

from __future__ import annotations
from typing import Generator, List, Optional, Set, Tuple, Deque
from collections import deque
import heapq
import math

from grid import Cell, Grid, CellType, reconstruct_path
from config import Colors


# Type alias for algorithm yield values
# (frontier_cells, visited_cells, current_cell, path_cells, done, found_path)
AlgorithmStep = Tuple[
    List[Cell],      # Current frontier
    List[Cell],      # Visited cells this step
    Optional[Cell],  # Currently processing cell
    List[Cell],      # Final path (empty until found)
    bool,            # Done flag
    bool             # Path found flag
]


def manhattan_distance(a: Cell, b: Cell) -> int:
    """Calculate Manhattan distance heuristic between two cells."""
    return abs(a.row - b.row) + abs(a.col - b.col)


def bfs_generator(grid: Grid) -> Generator[AlgorithmStep, None, None]:
    """
    Breadth-First Search generator.
    Explores level by level, guarantees shortest path in unweighted grid.

    Yields:
        Tuple of (frontier, visited_this_step, current, path, done, found)
    """
    start = grid.get_start_cell()
    goal = grid.get_goal_cell()

    if not start or not goal:
        yield [], [], None, [], True, False
        return

    # Reset search state
    for cell in grid.get_all_cells():
        cell.reset_costs()
        if cell.cell_type in (CellType.VISITED, CellType.FRONTIER, CellType.PATH, CellType.CURRENT):
            cell.cell_type = CellType.EMPTY

    # Restore start and goal
    start.cell_type = CellType.START
    goal.cell_type = CellType.GOAL

    queue: Deque[Cell] = deque([start])
    visited: Set[Cell] = {start}
    start.g_cost = 0
    prev_current: Optional[Cell] = None

    while queue:
        if prev_current is not None and prev_current not in (start, goal):
            prev_current.cell_type = CellType.VISITED

        current = queue.popleft()
        if current not in (start, goal):
            current.cell_type = CellType.CURRENT
        prev_current = current

        # Check if goal reached
        if current == goal:
            path = reconstruct_path(goal)
            for cell in path:
                if cell not in (start, goal):
                    cell.cell_type = CellType.PATH
            yield [], [], None, path, True, True
            return

        # Explore neighbors
        newly_visited: List[Cell] = []
        for neighbor in grid.get_neighbors(current):
            if neighbor not in visited:
                visited.add(neighbor)
                neighbor.parent = current
                neighbor.g_cost = current.g_cost + 1
                queue.append(neighbor)
                newly_visited.append(neighbor)
                if neighbor not in (start, goal):
                    neighbor.cell_type = CellType.FRONTIER

        yield [c for c in queue], newly_visited, current, [], False, False

    if prev_current is not None and prev_current not in (start, goal):
        prev_current.cell_type = CellType.VISITED

    # No path found
    yield [], [], None, [], True, False


def dfs_generator(grid: Grid) -> Generator[AlgorithmStep, None, None]:
    """
    Depth-First Search generator.
    Explores as deep as possible before backtracking.
    Does NOT guarantee shortest path.

    Yields:
        Tuple of (frontier, visited_this_step, current, path, done, found)
    """
    start = grid.get_start_cell()
    goal = grid.get_goal_cell()

    if not start or not goal:
        yield [], [], None, [], True, False
        return

    # Reset search state
    for cell in grid.get_all_cells():
        cell.reset_costs()
        if cell.cell_type in (CellType.VISITED, CellType.FRONTIER, CellType.PATH, CellType.CURRENT):
            cell.cell_type = CellType.EMPTY

    # Restore start and goal
    start.cell_type = CellType.START
    goal.cell_type = CellType.GOAL

    stack: List[Cell] = [start]
    visited: Set[Cell] = {start}
    start.g_cost = 0
    prev_current: Optional[Cell] = None

    while stack:
        if prev_current is not None and prev_current not in (start, goal):
            prev_current.cell_type = CellType.VISITED

        current = stack.pop()
        if current not in (start, goal):
            current.cell_type = CellType.CURRENT
        prev_current = current

        # Check if goal reached
        if current == goal:
            path = reconstruct_path(goal)
            for cell in path:
                if cell not in (start, goal):
                    cell.cell_type = CellType.PATH
            yield [], [], None, path, True, True
            return

        # Explore neighbors (add to stack for DFS)
        neighbors = grid.get_neighbors(current)
        newly_visited: List[Cell] = []
        # Reverse for consistent visual order (up, left, down, right -> right, down, left, up on stack)
        for neighbor in reversed(neighbors):
            if neighbor not in visited:
                visited.add(neighbor)
                neighbor.parent = current
                neighbor.g_cost = current.g_cost + 1
                stack.append(neighbor)
                newly_visited.append(neighbor)
                if neighbor not in (start, goal):
                    neighbor.cell_type = CellType.FRONTIER

        yield [c for c in stack], newly_visited, current, [], False, False

    if prev_current is not None and prev_current not in (start, goal):
        prev_current.cell_type = CellType.VISITED

    # No path found
    yield [], [], None, [], True, False


def astar_generator(grid: Grid, allow_diagonal: bool = False) -> Generator[AlgorithmStep, None, None]:
    """
    A* Search generator with Manhattan distance heuristic.
    Optimal and complete with admissible heuristic.

    Args:
        grid: The grid to search
        allow_diagonal: Whether to allow diagonal movement

    Yields:
        Tuple of (frontier, visited_this_step, current, path, done, found)
    """
    start = grid.get_start_cell()
    goal = grid.get_goal_cell()

    if not start or not goal:
        yield [], [], None, [], True, False
        return

    # Reset search state
    for cell in grid.get_all_cells():
        cell.reset_costs()
        if cell.cell_type in (CellType.VISITED, CellType.FRONTIER, CellType.PATH, CellType.CURRENT):
            cell.cell_type = CellType.EMPTY

    # Restore start and goal
    start.cell_type = CellType.START
    goal.cell_type = CellType.GOAL

    # Priority queue: (f_cost, tiebreaker, cell)
    # Tiebreaker ensures consistent ordering for equal f_costs
    counter = 0
    open_set: List[Tuple[float, int, Cell]] = []
    open_set_hash: Set[Cell] = set()
    closed_set: Set[Cell] = set()

    start.g_cost = 0
    start.h_cost = manhattan_distance(start, goal)
    start.f_cost = start.g_cost + start.h_cost
    heapq.heappush(open_set, (start.f_cost, counter, start))
    open_set_hash.add(start)
    counter += 1
    prev_current: Optional[Cell] = None

    while open_set:
        if prev_current is not None and prev_current not in (start, goal):
            prev_current.cell_type = CellType.VISITED

        current = heapq.heappop(open_set)[2]
        open_set_hash.remove(current)
        closed_set.add(current)
        if current not in (start, goal):
            current.cell_type = CellType.CURRENT
        prev_current = current

        # Check if goal reached
        if current == goal:
            path = reconstruct_path(goal)
            for cell in path:
                if cell not in (start, goal):
                    cell.cell_type = CellType.PATH
            yield [], [], None, path, True, True
            return

        # Explore neighbors
        newly_added: List[Cell] = []
        for neighbor in grid.get_neighbors(current, allow_diagonal=allow_diagonal):
            if neighbor in closed_set:
                continue

            # Calculate tentative g_cost
            # Diagonal movement costs sqrt(2) ≈ 1.414, cardinal costs 1
            if allow_diagonal and neighbor.row != current.row and neighbor.col != current.col:
                tentative_g = current.g_cost + 1.414
            else:
                tentative_g = current.g_cost + 1

            if tentative_g < neighbor.g_cost:
                neighbor.parent = current
                neighbor.g_cost = tentative_g
                neighbor.h_cost = manhattan_distance(neighbor, goal)
                neighbor.f_cost = neighbor.g_cost + neighbor.h_cost

                if neighbor not in open_set_hash:
                    heapq.heappush(open_set, (neighbor.f_cost, counter, neighbor))
                    open_set_hash.add(neighbor)
                    counter += 1
                    newly_added.append(neighbor)
                    if neighbor not in (start, goal):
                        neighbor.cell_type = CellType.FRONTIER

        frontier_list = [item[2] for item in open_set]
        yield frontier_list, newly_added, current, [], False, False

    if prev_current is not None and prev_current not in (start, goal):
        prev_current.cell_type = CellType.VISITED

    # No path found
    yield [], [], None, [], True, False


def dijkstra_generator(grid: Grid, allow_diagonal: bool = False) -> Generator[AlgorithmStep, None, None]:
    """
    Dijkstra's Algorithm generator.
    Finds shortest path in weighted graph (uniform weights here).
    Equivalent to A* with zero heuristic.

    Args:
        grid: The grid to search
        allow_diagonal: Whether to allow diagonal movement

    Yields:
        Tuple of (frontier, visited_this_step, current, path, done, found)
    """
    start = grid.get_start_cell()
    goal = grid.get_goal_cell()

    if not start or not goal:
        yield [], [], None, [], True, False
        return

    # Reset search state
    for cell in grid.get_all_cells():
        cell.reset_costs()
        if cell.cell_type in (CellType.VISITED, CellType.FRONTIER, CellType.PATH, CellType.CURRENT):
            cell.cell_type = CellType.EMPTY

    # Restore start and goal
    start.cell_type = CellType.START
    goal.cell_type = CellType.GOAL

    # Priority queue: (g_cost, tiebreaker, cell)
    # For Dijkstra, f_cost = g_cost (no heuristic)
    counter = 0
    open_set: List[Tuple[float, int, Cell]] = []
    open_set_hash: Set[Cell] = set()
    closed_set: Set[Cell] = set()

    start.g_cost = 0
    start.f_cost = 0  # For Dijkstra, f_cost = g_cost
    heapq.heappush(open_set, (start.g_cost, counter, start))
    open_set_hash.add(start)
    counter += 1
    prev_current: Optional[Cell] = None

    while open_set:
        if prev_current is not None and prev_current not in (start, goal):
            prev_current.cell_type = CellType.VISITED

        current = heapq.heappop(open_set)[2]
        open_set_hash.remove(current)
        closed_set.add(current)
        if current not in (start, goal):
            current.cell_type = CellType.CURRENT
        prev_current = current

        # Check if goal reached
        if current == goal:
            path = reconstruct_path(goal)
            for cell in path:
                if cell not in (start, goal):
                    cell.cell_type = CellType.PATH
            yield [], [], None, path, True, True
            return

        # Explore neighbors
        newly_added: List[Cell] = []
        for neighbor in grid.get_neighbors(current, allow_diagonal=allow_diagonal):
            if neighbor in closed_set:
                continue

            # Calculate tentative g_cost
            # Diagonal movement costs sqrt(2) ≈ 1.414, cardinal costs 1
            if allow_diagonal and neighbor.row != current.row and neighbor.col != current.col:
                tentative_g = current.g_cost + 1.414
            else:
                tentative_g = current.g_cost + 1

            if tentative_g < neighbor.g_cost:
                neighbor.parent = current
                neighbor.g_cost = tentative_g
                neighbor.f_cost = tentative_g  # No heuristic for Dijkstra

                if neighbor not in open_set_hash:
                    heapq.heappush(open_set, (neighbor.g_cost, counter, neighbor))
                    open_set_hash.add(neighbor)
                    counter += 1
                    newly_added.append(neighbor)
                    if neighbor not in (start, goal):
                        neighbor.cell_type = CellType.FRONTIER

        frontier_list = [item[2] for item in open_set]
        yield frontier_list, newly_added, current, [], False, False

    if prev_current is not None and prev_current not in (start, goal):
        prev_current.cell_type = CellType.VISITED

    # No path found
    yield [], [], None, [], True, False


# Algorithm registry for easy access
ALGORITHMS = {
    "BFS": bfs_generator,
    "DFS": dfs_generator,
    "Dijkstra": dijkstra_generator,
    "A*": astar_generator,
}

ALGORITHM_NAMES = list(ALGORITHMS.keys())