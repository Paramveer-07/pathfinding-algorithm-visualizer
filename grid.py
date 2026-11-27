"""
Grid and Cell classes for pathfinding visualization.
Manages 2D grid state, cell types, neighbors, and grid operations.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Tuple, Optional, Set, Iterator
import random
import pygame

from config import (
    GRID_ROWS, GRID_COLS, CELL_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y,
    Colors,
)


class CellType(Enum):
    """Enumeration of possible cell states."""
    EMPTY = "empty"
    WALL = "wall"
    START = "start"
    GOAL = "goal"
    VISITED = "visited"
    FRONTIER = "frontier"
    PATH = "path"
    CURRENT = "current"


@dataclass
class Cell:
    """
    Represents a single cell in the grid.

    Attributes:
        row: Row index (y-coordinate)
        col: Column index (x-coordinate)
        cell_type: Current state of the cell
    """
    row: int
    col: int
    cell_type: CellType = CellType.EMPTY

    # For pathfinding algorithms
    parent: Optional[Cell] = None
    g_cost: float = float('inf')      # Cost from start
    h_cost: float = float('inf')      # Heuristic cost to goal
    f_cost: float = float('inf')      # Total cost (g + h)

    def __lt__(self, other: Cell) -> bool:
        """Enable priority queue ordering by f_cost."""
        return self.f_cost < other.f_cost

    def __hash__(self) -> int:
        """Hash cell by its unique grid coordinates so it can be stored in sets/dicts."""
        return hash((self.row, self.col))

    def __eq__(self, other: object) -> bool:
        """Compare cells by their grid coordinates."""
        if not isinstance(other, Cell):
            return NotImplemented
        return self.row == other.row and self.col == other.col

    def reset_costs(self) -> None:
        """Reset pathfinding costs for a new search."""
        self.parent = None
        self.g_cost = float('inf')
        self.h_cost = float('inf')
        self.f_cost = float('inf')

    def is_traversable(self) -> bool:
        """Check if cell can be traversed (not a wall)."""
        return self.cell_type != CellType.WALL

    def get_color(self) -> Tuple[int, int, int]:
        """Get the render color for this cell's current type."""
        color_map = {
            CellType.EMPTY: Colors.CELL_EMPTY,
            CellType.WALL: Colors.CELL_WALL,
            CellType.START: Colors.CELL_START,
            CellType.GOAL: Colors.CELL_GOAL,
            CellType.VISITED: Colors.CELL_VISITED,
            CellType.FRONTIER: Colors.CELL_FRONTIER,
            CellType.PATH: Colors.CELL_PATH,
            CellType.CURRENT: Colors.CELL_CURRENT,
        }
        return color_map.get(self.cell_type, Colors.CELL_EMPTY)

    def get_rect(self) -> pygame.Rect:
        """Get the pygame Rect for rendering this cell."""
        x = GRID_OFFSET_X + self.col * CELL_SIZE
        y = GRID_OFFSET_Y + self.row * CELL_SIZE
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def contains_point(self, pos: Tuple[int, int]) -> bool:
        """Check if a screen position falls within this cell."""
        return self.get_rect().collidepoint(pos)


class Grid:
    """
    Manages the 2D grid of cells, including pathfinding state,
    start/goal positions, and grid operations.
    """

    def __init__(self, rows: int = GRID_ROWS, cols: int = GRID_COLS):
        self.rows = rows
        self.cols = cols
        self.cells: List[List[Cell]] = []
        self.start_pos: Tuple[int, int] = (rows // 2, 1)
        self.goal_pos: Tuple[int, int] = (rows // 2, cols - 2)
        self._initialize_grid()
        self._place_start_goal()

    def _initialize_grid(self) -> None:
        """Create the 2D array of cells."""
        self.cells = [
            [Cell(row, col) for col in range(self.cols)]
            for row in range(self.rows)
        ]

    def _place_start_goal(self) -> None:
        """Place start and goal cells at default positions."""
        sr, sc = self.start_pos
        gr, gc = self.goal_pos
        self.cells[sr][sc].cell_type = CellType.START
        self.cells[gr][gc].cell_type = CellType.GOAL

    def get_cell(self, row: int, col: int) -> Optional[Cell]:
        """Safely get a cell at the given coordinates."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.cells[row][col]
        return None

    def get_cell_at_pos(self, pos: Tuple[int, int]) -> Optional[Cell]:
        """Get the cell at a screen position."""
        x, y = pos
        col = (x - GRID_OFFSET_X) // CELL_SIZE
        row = (y - GRID_OFFSET_Y) // CELL_SIZE
        return self.get_cell(row, col)

    def set_cell_type(self, row: int, col: int, cell_type: CellType) -> bool:
        """
        Set a cell's type, handling start/goal uniqueness.
        Returns True if successful.
        """
        cell = self.get_cell(row, col)
        if not cell:
            return False

        # Handle start cell uniqueness
        if cell_type == CellType.START:
            old_start = self.get_cell(*self.start_pos)
            if old_start:
                old_start.cell_type = CellType.EMPTY
            self.start_pos = (row, col)

        # Handle goal cell uniqueness
        elif cell_type == CellType.GOAL:
            old_goal = self.get_cell(*self.goal_pos)
            if old_goal:
                old_goal.cell_type = CellType.EMPTY
            self.goal_pos = (row, col)

        # Clear old start/goal if overwritten
        elif cell.cell_type == CellType.START:
            self.start_pos = (-1, -1)
        elif cell.cell_type == CellType.GOAL:
            self.goal_pos = (-1, -1)

        cell.cell_type = cell_type
        return True

    def get_neighbors(self, cell: Cell, allow_diagonal: bool = False) -> List[Cell]:
        """
        Get traversable neighbors of a cell.

        Args:
            cell: The cell to get neighbors for
            allow_diagonal: Whether to include diagonal neighbors

        Returns:
            List of neighboring cells that can be traversed
        """
        neighbors = []
        directions = [
            (-1, 0), (1, 0), (0, -1), (0, 1),  # Cardinal
        ]
        if allow_diagonal:
            directions += [
                (-1, -1), (-1, 1), (1, -1), (1, 1),  # Diagonal
            ]

        for dr, dc in directions:
            nr, nc = cell.row + dr, cell.col + dc
            neighbor = self.get_cell(nr, nc)
            if neighbor and neighbor.is_traversable():
                neighbors.append(neighbor)

        return neighbors

    def reset_search_state(self) -> None:
        """Reset all cells to ready for a new search (keep walls, start, goal)."""
        for row in self.cells:
            for cell in row:
                cell.reset_costs()
                if cell.cell_type in (CellType.VISITED, CellType.FRONTIER, CellType.PATH, CellType.CURRENT):
                    cell.cell_type = CellType.EMPTY

    def full_reset(self) -> None:
        """Completely reset the grid to initial state."""
        self._initialize_grid()
        self._place_start_goal()

    def clear_walls(self) -> None:
        """Remove all walls, keep start and goal."""
        for row in self.cells:
            for cell in row:
                if cell.cell_type == CellType.WALL:
                    cell.cell_type = CellType.EMPTY

    def generate_random_maze(self, density: float = 0.3, seed: Optional[int] = None) -> None:
        """
        Generate a random maze with walls.

        Args:
            density: Probability of each cell being a wall (0.0 to 1.0)
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)

        self.clear_walls()

        for row in self.cells:
            for cell in row:
                # Don't place walls on start or goal
                if cell.cell_type in (CellType.START, CellType.GOAL):
                    continue
                if random.random() < density:
                    cell.cell_type = CellType.WALL

    def generate_perfect_maze(self, seed: Optional[int] = None) -> None:
        """
        Generate a perfect maze using randomized depth-first search.
        Every cell is reachable, no loops.
        """
        if seed is not None:
            random.seed(seed)

        # Start with all walls
        for row in self.cells:
            for cell in row:
                if cell.cell_type not in (CellType.START, CellType.GOAL):
                    cell.cell_type = CellType.WALL

        # Carve passages using DFS
        def carve(r: int, c: int) -> None:
            cell = self.get_cell(r, c)
            if not cell or cell.cell_type != CellType.WALL:
                return

            cell.cell_type = CellType.EMPTY

            # Randomize directions
            directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
            random.shuffle(directions)

            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                ncell = self.get_cell(nr, nc)
                if ncell and ncell.cell_type == CellType.WALL:
                    # Carve the wall between
                    wr, wc = r + dr // 2, c + dc // 2
                    wcell = self.get_cell(wr, wc)
                    if wcell:
                        wcell.cell_type = CellType.EMPTY
                    carve(nr, nc)

        # Start from a random odd position
        start_r = random.randrange(1, self.rows, 2)
        start_c = random.randrange(1, self.cols, 2)
        carve(start_r, start_c)

        # Ensure start and goal are clear
        self._place_start_goal()

        # Clear path from start to ensure connectivity
        sr, sc = self.start_pos
        gr, gc = self.goal_pos
        self.get_cell(sr, sc).cell_type = CellType.START
        self.get_cell(gr, gc).cell_type = CellType.GOAL

    def get_start_cell(self) -> Optional[Cell]:
        """Get the start cell."""
        return self.get_cell(*self.start_pos)

    def get_goal_cell(self) -> Optional[Cell]:
        """Get the goal cell."""
        return self.get_cell(*self.goal_pos)

    def has_valid_start_goal(self) -> bool:
        """Check if both start and goal are placed."""
        return (0 <= self.start_pos[0] < self.rows and
                0 <= self.start_pos[1] < self.cols and
                0 <= self.goal_pos[0] < self.rows and
                0 <= self.goal_pos[1] < self.cols)

    def get_all_cells(self) -> Iterator[Cell]:
        """Iterate over all cells in the grid."""
        for row in self.cells:
            for cell in row:
                yield cell

    def get_bounds_rect(self) -> pygame.Rect:
        """Get the bounding rectangle of the entire grid."""
        return pygame.Rect(
            GRID_OFFSET_X,
            GRID_OFFSET_Y,
            self.cols * CELL_SIZE,
            self.rows * CELL_SIZE
        )

    def draw(self, surface: pygame.Surface) -> None:
        """Render the entire grid to the surface."""
        for cell in self.get_all_cells():
            rect = cell.get_rect()
            color = cell.get_color()
            pygame.draw.rect(surface, color, rect)
            # Draw subtle border
            pygame.draw.rect(surface, Colors.CELL_BORDER, rect, 1)


def reconstruct_path(goal_cell: Cell) -> List[Cell]:
    """
    Reconstruct the path from start to goal by following parent pointers.

    Args:
        goal_cell: The goal cell with parent chain set

    Returns:
        List of cells from start to goal (inclusive)
    """
    path = []
    current = goal_cell
    while current is not None:
        path.append(current)
        current = current.parent
    path.reverse()
    return path