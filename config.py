"""
Centralized configuration constants for the Interactive Pathfinding & Algorithm Visualizer.
All visual, timing, and grid parameters are defined here for easy tweaking.
"""

from typing import Tuple, Dict, List

# ──────────────────────────────────────────────
# Window & Rendering
# ──────────────────────────────────────────────
WINDOW_WIDTH: int = 1200
WINDOW_HEIGHT: int = 800
FPS: int = 60

# Tab bar
TAB_HEIGHT: int = 45
TAB_FONT_SIZE: int = 18

# ──────────────────────────────────────────────
# Grid Pathfinding Configuration
# ──────────────────────────────────────────────
GRID_ROWS: int = 30
GRID_COLS: int = 40
CELL_SIZE: int = 18
GRID_OFFSET_X: int = 20
GRID_OFFSET_Y: int = TAB_HEIGHT + 137  # Space for tab bar, buttons, and speed controls

# Colors (R, G, B)
class Colors:
    # Background & UI
    BACKGROUND: Tuple[int, int, int] = (25, 28, 35)
    PANEL_BG: Tuple[int, int, int] = (35, 39, 48)
    PANEL_BORDER: Tuple[int, int, int] = (60, 65, 75)
    TEXT_PRIMARY: Tuple[int, int, int] = (230, 230, 235)
    TEXT_SECONDARY: Tuple[int, int, int] = (160, 165, 175)
    TEXT_MUTED: Tuple[int, int, int] = (100, 105, 115)

    # Grid cells
    CELL_EMPTY: Tuple[int, int, int] = (40, 44, 52)
    CELL_WALL: Tuple[int, int, int] = (30, 33, 40)
    CELL_START: Tuple[int, int, int] = (76, 175, 80)      # Green
    CELL_GOAL: Tuple[int, int, int] = (244, 67, 54)       # Red
    CELL_VISITED: Tuple[int, int, int] = (66, 165, 245)    # Blue
    CELL_FRONTIER: Tuple[int, int, int] = (255, 193, 7)   # Amber
    CELL_PATH: Tuple[int, int, int] = (156, 39, 176)      # Purple
    CELL_CURRENT: Tuple[int, int, int] = (255, 235, 59)   # Yellow
    CELL_BORDER: Tuple[int, int, int] = (55, 60, 70)

    # Buttons
    BTN_DEFAULT: Tuple[int, int, int] = (55, 60, 70)
    BTN_HOVER: Tuple[int, int, int] = (75, 80, 95)
    BTN_ACTIVE: Tuple[int, int, int] = (100, 140, 200)
    BTN_DISABLED: Tuple[int, int, int] = (45, 48, 55)
    BTN_TEXT: Tuple[int, int, int] = (230, 230, 235)
    BTN_TEXT_DISABLED: Tuple[int, int, int] = (100, 105, 115)

    # Tabs
    TAB_ACTIVE: Tuple[int, int, int] = (100, 140, 200)
    TAB_INACTIVE: Tuple[int, int, int] = (45, 48, 55)
    TAB_HOVER: Tuple[int, int, int] = (65, 70, 85)
    TAB_TEXT: Tuple[int, int, int] = (230, 230, 235)
    TAB_TEXT_MUTED: Tuple[int, int, int] = (140, 145, 155)

    # Search Visualizer
    ARRAY_BG: Tuple[int, int, int] = (35, 39, 48)
    ARRAY_EMPTY: Tuple[int, int, int] = (50, 55, 65)
    ARRAY_CURRENT: Tuple[int, int, int] = (255, 235, 59)
    ARRAY_COMPARING: Tuple[int, int, int] = (255, 152, 0)  # Orange
    ARRAY_FOUND: Tuple[int, int, int] = (76, 175, 80)
    ARRAY_SORTED: Tuple[int, int, int] = (66, 165, 245)
    ARRAY_UNSORTED_WARN: Tuple[int, int, int] = (255, 87, 34)

    # HUD/Metrics
    HUD_BG: Tuple[int, int, int] = (30, 33, 40)
    HUD_BORDER: Tuple[int, int, int] = (60, 65, 75)
    METRIC_LABEL: Tuple[int, int, int] = (140, 145, 155)
    METRIC_VALUE: Tuple[int, int, int] = (230, 230, 235)
    METRIC_GOOD: Tuple[int, int, int] = (76, 175, 80)
    METRIC_WARN: Tuple[int, int, int] = (255, 193, 7)
    METRIC_BAD: Tuple[int, int, int] = (244, 67, 54)

# ──────────────────────────────────────────────
# Animation Speed Presets
# ──────────────────────────────────────────────
class AnimationSpeed:
    SLOW: float = 0.08    # 80ms per step
    MEDIUM: float = 0.03  # 30ms per step
    FAST: float = 0.01    # 10ms per step
    INSTANT: float = 0.0  # No delay

    PRESETS: Dict[str, float] = {
        "Slow": SLOW,
        "Medium": MEDIUM,
        "Fast": FAST,
        "Instant": INSTANT,
    }

    DEFAULT: str = "Medium"

# ──────────────────────────────────────────────
# Search Visualizer Configuration
# ──────────────────────────────────────────────
SEARCH_ARRAY_SIZE: int = 20
SEARCH_ARRAY_MIN_VAL: int = 1
SEARCH_ARRAY_MAX_VAL: int = 100
SEARCH_BOX_WIDTH: int = 60
SEARCH_BOX_HEIGHT: int = 54
SEARCH_BOX_SPACING: int = 12
SEARCH_COLS: int = 10
SEARCH_ROW_SPACING: int = 34
SEARCH_START_X: int = 35
SEARCH_START_Y: int = TAB_HEIGHT + 160
SEARCH_FONT_SIZE: int = 16
SEARCH_INDEX_FONT_SIZE: int = 12

# ──────────────────────────────────────────────
# Font Sizes
# ──────────────────────────────────────────────
FONT_SMALL: int = 12
FONT_MEDIUM: int = 14
FONT_LARGE: int = 18
FONT_XLARGE: int = 24
FONT_HUD: int = 13

# ──────────────────────────────────────────────
# Keyboard Shortcuts
# ──────────────────────────────────────────────
KEY_BINDINGS: Dict[str, int] = {
    "toggle_run": ord(' '),           # Space
    "step": ord('s'),                 # S
    "reset": ord('r'),                # R
    "clear_walls": ord('c'),          # C
    "random_maze": ord('m'),          # M
    "set_start": ord('1'),            # 1
    "set_goal": ord('2'),             # 2
    "set_wall": ord('3'),             # 3
    "speed_slow": ord('q'),           # Q
    "speed_medium": ord('w'),         # W
    "speed_fast": ord('e'),           # E
    "speed_instant": ord('f'),        # F
    "tab_pathfinding": ord('1'),      # 1 (with Ctrl)
    "tab_search": ord('2'),           # 2 (with Ctrl)
}

# ──────────────────────────────────────────────
# Algorithm Info for HUD
# ──────────────────────────────────────────────
ALGORITHM_INFO: Dict[str, Dict] = {
    "BFS": {
        "name": "Breadth-First Search",
        "time_complexity": "O(V + E)",
        "space_complexity": "O(V)",
        "optimal": True,
        "complete": True,
        "description": "Explores level by level. Guarantees shortest path in unweighted graphs.",
    },
    "DFS": {
        "name": "Depth-First Search",
        "time_complexity": "O(V + E)",
        "space_complexity": "O(V)",
        "optimal": False,
        "complete": True,
        "description": "Explores as deep as possible before backtracking. Does not guarantee shortest path.",
    },
    "Dijkstra": {
        "name": "Dijkstra's Algorithm",
        "time_complexity": "O((V + E) log V)",
        "space_complexity": "O(V)",
        "optimal": True,
        "complete": True,
        "description": "Uniform-cost search using priority queue. Guarantees shortest path in weighted graphs. Equivalent to A* with zero heuristic.",
    },
    "A*": {
        "name": "A* Search (Manhattan)",
        "time_complexity": "O(b^d)",
        "space_complexity": "O(b^d)",
        "optimal": True,
        "complete": True,
        "description": "Uses heuristic (Manhattan distance) to guide search. Optimal with admissible heuristic.",
    },
    "Linear Search": {
        "name": "Linear Search",
        "time_complexity": "O(n)",
        "space_complexity": "O(1)",
        "optimal": True,
        "complete": True,
        "description": "Checks each element sequentially. Simple but slow for large arrays.",
    },
    "Binary Search": {
        "name": "Binary Search",
        "time_complexity": "O(log n)",
        "space_complexity": "O(1)",
        "optimal": True,
        "complete": True,
        "description": "Requires sorted array. Divides search space in half each step. Much faster for large arrays.",
    },
}