#!/usr/bin/env python3
"""
Interactive Pathfinding & Algorithm Visualizer
Main application controller & Pygame loop.

Course: CSM216 - Core Python & OOP
Features:
- Grid Pathfinding: BFS, DFS, Dijkstra, A* Search with step-by-step visualization
- Linear vs Binary Search: Step-by-step array search visualization
"""

from __future__ import annotations
import sys
import os
import time
import traceback
from typing import Optional, List, Dict, Any
import pygame

# Local imports
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS, Colors,
    GRID_ROWS, GRID_COLS, CELL_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y,
    TAB_HEIGHT, AnimationSpeed, ALGORITHM_INFO, KEY_BINDINGS,
    FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_HUD,
    SEARCH_ARRAY_SIZE, SEARCH_START_X, SEARCH_BOX_WIDTH, SEARCH_BOX_SPACING,
)
from grid import Grid, Cell, CellType
from algorithms import ALGORITHMS, ALGORITHM_NAMES, bfs_generator, dfs_generator, astar_generator, dijkstra_generator, AlgorithmStep
from search_visualizer import SearchVisualizer, SearchAlgorithm, SearchState
from ui import (
    Button, ButtonGroup, Tab, TabBar, HUDPanel, AlgorithmInfoPanel,
    SpeedControl, LegendPanel, InputBox, create_button_row,
)

# Initialize pygame
pygame.init()
pygame.font.init()


class Application:
    """Main application controller."""

    def __init__(self):
        # Window setup
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Interactive Pathfinding & Algorithm Visualizer - CSM216")
        self.clock = pygame.time.Clock()
        self.running = True

        # State
        self.current_mode = "pathfinding"  # "pathfinding" or "search"
        self.current_algorithm = "BFS"
        self.auto_running = False
        self.step_mode = False

        # Speed control
        self.current_speed = "Medium"
        self.step_delay = AnimationSpeed.PRESETS[self.current_speed]
        self.last_auto_step = 0.0

        # Pathfinding components
        self.grid = Grid(GRID_ROWS, GRID_COLS)
        self.pathfinding_generator: Optional[AlgorithmStep] = None
        self.pathfinding_done = False
        self.path_found = False

        # Search components
        self.search_visualizer = SearchVisualizer(SEARCH_ARRAY_SIZE)

        # UI Components
        self._setup_ui()

        # Input state
        self.mouse_pos = (0, 0)
        self.mouse_pressed = False
        self.drag_mode: str = "wall"  # "wall", "start", "goal"
        self._active_drag_action: Optional[str] = None  # "start", "goal", "paint_wall", "erase_wall"
        self.keys_held = set()

        # Metrics
        self.frame_count = 0
        self.last_fps_update = 0
        self.current_fps = 0

    def _setup_ui(self) -> None:
        """Initialize all UI components."""
        # Tab bar
        tabs = [
            Tab("Grid Pathfinding", "pathfinding", pygame.Rect(0, 0, 0, TAB_HEIGHT)),
            Tab("Linear vs Binary Search", "search", pygame.Rect(0, 0, 0, TAB_HEIGHT)),
        ]
        self.tab_bar = TabBar(tabs, 0, 0, WINDOW_WIDTH, TAB_HEIGHT)

        # Pathfinding mode buttons
        pf_y = TAB_HEIGHT + 10
        self.pf_algorithm_buttons = create_button_row(
            [("BFS", lambda: self._set_algorithm("BFS")),
             ("DFS", lambda: self._set_algorithm("DFS")),
             ("Dijkstra", lambda: self._set_algorithm("Dijkstra")),
             ("A*", lambda: self._set_algorithm("A*"))],
            20, pf_y, 90, 35, 8
        )
        self.pf_algo_group = ButtonGroup(self.pf_algorithm_buttons)
        self.pf_algo_group.set_selected(self.pf_algorithm_buttons[0])

        # Pathfinding action buttons
        action_y = pf_y + 45
        self.pf_action_buttons = create_button_row(
            [("Run", self._toggle_auto),
             ("Step", self._do_step),
             ("Reset", self._reset_pathfinding),
             ("Clear Walls", self._clear_walls),
             ("Random Maze", self._random_maze),
             ("Perfect Maze", self._perfect_maze)],
            20, action_y, 110, 32, 8
        )

        # Speed control
        self.speed_control = SpeedControl(20, action_y + 42, self._on_speed_change)

        # Grid edit tool buttons (Set Start / Set Goal / Draw Wall) beside SpeedControl
        self.pf_tool_buttons = create_button_row(
            [("Set Start", lambda: self._set_grid_tool("start")),
             ("Set Goal", lambda: self._set_grid_tool("goal")),
             ("Draw Wall", lambda: self._set_grid_tool("wall"))],
            390, action_y + 42, 95, 30, 6
        )
        self.pf_tool_group = ButtonGroup(self.pf_tool_buttons)
        self.pf_tool_group.set_selected(self.pf_tool_buttons[2])  # Default: Draw Wall

        # Search mode buttons
        search_y = TAB_HEIGHT + 10
        self.search_algo_buttons = create_button_row(
            [("Linear", lambda: self._set_search_algorithm(SearchAlgorithm.LINEAR)),
             ("Binary", lambda: self._set_search_algorithm(SearchAlgorithm.BINARY))],
            20, search_y, 100, 35, 10
        )
        self.search_algo_group = ButtonGroup(self.search_algo_buttons)
        self.search_algo_group.set_selected(self.search_algo_buttons[0])

        # Search action buttons
        search_action_y = search_y + 45
        self.search_action_buttons = create_button_row(
            [("Run Search", self._start_search),
             ("Step", self._do_search_step),
             ("Reset", self._reset_search),
             ("Random Array", self._random_array),
             ("Sorted Array", self._sorted_array),
             ("Sort Array", self._sort_array)],
            20, search_action_y, 110, 32, 8
        )

        # Target input for search (placed beside speed control to avoid overlap)
        self.target_input = InputBox(
            485, search_action_y + 42, 90, 30,
            initial_text="42", numeric_only=True,
            callback=self._on_target_change
        )
        self.search_visualizer.set_target(self.target_input.get_value())

        # HUD Panels (sized to fit cleanly within WINDOW_HEIGHT)
        hud_x = WINDOW_WIDTH - 280
        self.hud = HUDPanel(hud_x, TAB_HEIGHT + 10, 260, 280, "Metrics")
        self.algo_info = AlgorithmInfoPanel(hud_x, TAB_HEIGHT + 300, 260, 230)
        self.legend = LegendPanel(hud_x, TAB_HEIGHT + 540, 260)

        # Keyboard shortcuts hint
        self.shortcuts_hint = [
            "SPACE: Run/Pause  |  S: Step  |  R: Reset  |  C: Clear Walls",
            "M: Random Maze  |  P: Perfect Maze  |  1/2/3: Set Start/Goal/Wall",
            "Q/W/E/F: Slow/Medium/Fast/Instant  |  Ctrl+1/2: Switch Tabs",
        ]

    def _set_grid_tool(self, tool: str) -> None:
        """Select grid editing tool ('start', 'goal', or 'wall') and sync tool buttons."""
        self.drag_mode = tool
        idx_map = {"start": 0, "goal": 1, "wall": 2}
        if tool in idx_map:
            self.pf_tool_group.set_selected(self.pf_tool_buttons[idx_map[tool]])

    def _on_target_change(self, value: str) -> None:
        """Handle search target input updates safely."""
        try:
            parsed = int(value) if value not in ("", "-") else 0
        except ValueError:
            parsed = 0
        self.search_visualizer.set_target(parsed)

    def _on_speed_change(self, speed_name: str) -> None:
        """Handle speed preset change."""
        self.current_speed = speed_name
        self.step_delay = AnimationSpeed.PRESETS[speed_name]
        search_delays = {
            "Slow": 0.6,
            "Medium": 0.3,
            "Fast": 0.1,
            "Instant": 0.0,
        }
        self.search_visualizer.step_delay = search_delays.get(speed_name, 0.3)

    def _set_algorithm(self, name: str) -> None:
        """Set the current pathfinding algorithm."""
        self.current_algorithm = name
        self._reset_pathfinding()
        self._update_algorithm_info()

    def _set_search_algorithm(self, algo: SearchAlgorithm) -> None:
        """Set the current search algorithm."""
        self.search_visualizer.algorithm = algo
        self._reset_search()
        self._update_algorithm_info()

    def _update_algorithm_info(self) -> None:
        """Update the algorithm info panel."""
        if self.current_mode == "pathfinding":
            info = ALGORITHM_INFO.get(self.current_algorithm, {})
            self.algo_info.set_algorithm(self.current_algorithm, info)
        else:
            algo_name = self.search_visualizer.algorithm.value
            info = ALGORITHM_INFO.get(algo_name, {})
            self.algo_info.set_algorithm(algo_name, info)

    def _toggle_auto(self) -> None:
        """Toggle auto-running (Run / Pause button)."""
        if self.current_mode == "pathfinding":
            if self.pathfinding_done:
                self._reset_pathfinding()
            if not self.pathfinding_generator:
                self._start_pathfinding()
            if self.pathfinding_generator:
                self.auto_running = not self.auto_running
                if self.auto_running:
                    self.last_auto_step = time.perf_counter()
        else:
            if self.search_visualizer.state == SearchState.IDLE:
                self._start_search()
                return  # _start_search already enables auto_step
            self.search_visualizer.auto_step = not self.search_visualizer.auto_step
            if self.search_visualizer.auto_step:
                self.search_visualizer.last_step_time = time.perf_counter()

    def _do_step(self) -> None:
        """Execute a single step and immediately force a render so the user sees it."""
        if self.current_mode == "pathfinding":
            self.auto_running = False
            if self.pathfinding_done:
                return
            if not self.pathfinding_generator:
                self._start_pathfinding()
            if self.pathfinding_generator:
                self._step_pathfinding()
                self.draw()   # <-- force render immediately
        else:
            self.search_visualizer.auto_step = False
            if self.search_visualizer.state == SearchState.IDLE:
                self.search_visualizer.start_search(self.search_visualizer.algorithm)
            if self.search_visualizer.state == SearchState.RUNNING:
                self.search_visualizer.step()
                self.draw()   # <-- force render immediately

    def _start_pathfinding(self) -> None:
        """Initialise the pathfinding generator (does NOT auto-start running)."""
        if not self.grid.has_valid_start_goal():
            return

        algo_func = ALGORITHMS.get(self.current_algorithm)
        if algo_func:
            self.grid.reset_search_state()
            self.pathfinding_generator = algo_func(self.grid)
            self.pathfinding_done = False
            self.path_found = False
            self.last_auto_step = time.perf_counter()

    def _step_pathfinding(self) -> bool:
        """Execute one step of pathfinding. Returns True if continuing."""
        if not self.pathfinding_generator or self.pathfinding_done:
            return False

        try:
            # Unpack the yield
            frontier, visited, current, path, done, found = next(self.pathfinding_generator)
            self.pathfinding_done = done
            self.path_found = found

            if done:
                self.auto_running = False
                self.pathfinding_generator = None

            return not done
        except StopIteration:
            self.pathfinding_done = True
            self.auto_running = False
            self.pathfinding_generator = None
            return False

    def _reset_pathfinding(self) -> None:
        """Reset pathfinding state."""
        self.pathfinding_generator = None
        self.pathfinding_done = False
        self.path_found = False
        self.auto_running = False
        self.grid.reset_search_state()

    def _clear_walls(self) -> None:
        """Clear all walls."""
        self._reset_pathfinding()
        self.grid.clear_walls()

    def _random_maze(self) -> None:
        """Generate random maze."""
        self._reset_pathfinding()
        self.grid.generate_random_maze(density=0.3)

    def _perfect_maze(self) -> None:
        """Generate perfect maze."""
        self._reset_pathfinding()
        self.grid.generate_perfect_maze()

    def _start_search(self) -> bool:
        """Start search visualization with auto-step enabled."""
        started = self.search_visualizer.start_search(self.search_visualizer.algorithm)
        if started:
            self.search_visualizer.auto_step = True
            self.search_visualizer.last_step_time = time.perf_counter()
        return started

    def _do_search_step(self) -> None:
        """Execute one search step."""
        if self.search_visualizer.state == SearchState.IDLE:
            self._start_search()
        elif self.search_visualizer.state == SearchState.RUNNING:
            self.search_visualizer.step()

    def _reset_search(self) -> None:
        """Reset search state."""
        self.search_visualizer.reset_search()
        self.search_visualizer.auto_step = False

    def _random_array(self) -> None:
        """Generate random unsorted array."""
        self.search_visualizer.generate_random_array(sorted=False)
        self._reset_search()

    def _sorted_array(self) -> None:
        """Generate random sorted array."""
        self.search_visualizer.generate_random_array(sorted=True)
        self._reset_search()

    def _sort_array(self) -> None:
        """Sort the current array."""
        self.search_visualizer.sort_array()
        self._reset_search()

    
    def handle_events(self) -> None:
        """Process all pygame events."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return

            # Global key handling
            if event.type == pygame.KEYDOWN:
                self.keys_held.add(event.key)
                self._handle_keydown(event)

            elif event.type == pygame.KEYUP:
                self.keys_held.discard(event.key)

            # Tab bar
            if self.tab_bar.handle_event(event):
                self.current_mode = self.tab_bar.get_active() or "pathfinding"
                self._on_mode_change()
                continue

            # Mode-specific UI
            if self.current_mode == "pathfinding":
                self._handle_pathfinding_events(event)
            else:
                self._handle_search_events(event)

            # Global UI
            self.speed_control.handle_event(event)

    def _handle_keydown(self, event: pygame.event.Event) -> None:
        """Handle global keyboard shortcuts."""
        key = event.key
        mods = pygame.key.get_mods()
        ctrl = mods & pygame.KMOD_CTRL

        # Tab switching with Ctrl+1, Ctrl+2
        if ctrl and key == pygame.K_1:
            self.tab_bar.set_active("pathfinding")
            self.current_mode = "pathfinding"
            self._on_mode_change()
        elif ctrl and key == pygame.K_2:
            self.tab_bar.set_active("search")
            self.current_mode = "search"
            self._on_mode_change()

        # Ignore single-key shortcuts while typing in the Target input box
        if self.current_mode == "search" and self.target_input.active:
            return

        # Space: toggle auto run
        if key == pygame.K_SPACE:
            self._toggle_auto()

        # S: step
        if key == pygame.K_s:
            self._do_step()

        # R: reset
        if key == pygame.K_r:
            if self.current_mode == "pathfinding":
                self._reset_pathfinding()
            else:
                self._reset_search()

        # C: clear walls
        if key == pygame.K_c and self.current_mode == "pathfinding":
            self._clear_walls()

        # M: random maze
        if key == pygame.K_m and self.current_mode == "pathfinding":
            self._random_maze()

        # P: perfect maze
        if key == pygame.K_p and self.current_mode == "pathfinding":
            self._perfect_maze()

        # 1/2/3: set drag mode (only in pathfinding)
        if self.current_mode == "pathfinding":
            if key == pygame.K_1:
                self._set_grid_tool("start")
            elif key == pygame.K_2:
                self._set_grid_tool("goal")
            elif key == pygame.K_3:
                self._set_grid_tool("wall")

        # Speed presets
        if key == pygame.K_q:
            self._on_speed_change("Slow")
            self._update_speed_buttons()
        elif key == pygame.K_w:
            self._on_speed_change("Medium")
            self._update_speed_buttons()
        elif key == pygame.K_e:
            self._on_speed_change("Fast")
            self._update_speed_buttons()
        elif key == pygame.K_f:
            self._on_speed_change("Instant")
            self._update_speed_buttons()

    def _update_speed_buttons(self) -> None:
        """Update speed control button states."""
        for btn in self.speed_control.buttons:
            btn.toggled = (btn.text == self.current_speed)

    def _on_mode_change(self) -> None:
        """Handle mode switch."""
        self._reset_pathfinding()
        self._reset_search()
        self._update_algorithm_info()

    def _handle_pathfinding_events(self, event: pygame.event.Event) -> None:
        """Handle events specific to pathfinding mode."""
        # Algorithm buttons
        self.pf_algo_group.handle_event(event)

        # Tool buttons (Set Start / Set Goal / Draw Wall)
        self.pf_tool_group.handle_event(event)

        # Action buttons
        for btn in self.pf_action_buttons:
            btn.handle_event(event)

        # Grid interaction
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.grid.get_bounds_rect().collidepoint(event.pos):
                cell = self.grid.get_cell_at_pos(event.pos)
                if cell:
                    self.mouse_pressed = True
                    if self.pathfinding_generator or self.pathfinding_done:
                        self._reset_pathfinding()

                    if self.drag_mode == "start":
                        if cell.cell_type != CellType.GOAL:
                            self.grid.set_cell_type(cell.row, cell.col, CellType.START)
                        self._active_drag_action = "start"
                    elif self.drag_mode == "goal":
                        if cell.cell_type != CellType.START:
                            self.grid.set_cell_type(cell.row, cell.col, CellType.GOAL)
                        self._active_drag_action = "goal"
                    else:
                        # Direct drag of Start or Goal cell even while in Draw Wall mode
                        if cell.cell_type == CellType.START:
                            self._active_drag_action = "start"
                        elif cell.cell_type == CellType.GOAL:
                            self._active_drag_action = "goal"
                        elif cell.cell_type == CellType.WALL:
                            cell.cell_type = CellType.EMPTY
                            self._active_drag_action = "erase_wall"
                        else:
                            cell.cell_type = CellType.WALL
                            self._active_drag_action = "paint_wall"

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.mouse_pressed = False
            self._active_drag_action = None

        elif event.type == pygame.MOUSEMOTION:
            self.mouse_pos = event.pos
            if self.mouse_pressed and self._active_drag_action:
                cell = self.grid.get_cell_at_pos(event.pos)
                if cell:
                    if self._active_drag_action == "start" and cell.cell_type != CellType.GOAL:
                        self.grid.set_cell_type(cell.row, cell.col, CellType.START)
                    elif self._active_drag_action == "goal" and cell.cell_type != CellType.START:
                        self.grid.set_cell_type(cell.row, cell.col, CellType.GOAL)
                    elif self._active_drag_action == "paint_wall" and cell.cell_type not in (CellType.START, CellType.GOAL):
                        cell.cell_type = CellType.WALL
                    elif self._active_drag_action == "erase_wall" and cell.cell_type not in (CellType.START, CellType.GOAL):
                        cell.cell_type = CellType.EMPTY

    def _handle_search_events(self, event: pygame.event.Event) -> None:
        """Handle events specific to search mode."""
        # Algorithm buttons
        self.search_algo_group.handle_event(event)

        # Action buttons
        for btn in self.search_action_buttons:
            btn.handle_event(event)

        # Target input
        self.target_input.handle_event(event)

    def update(self) -> None:
        """Update application state (called each frame)."""
        self.mouse_pos = pygame.mouse.get_pos()

        # Update UI hover states
        self.tab_bar.handle_event(pygame.event.Event(pygame.MOUSEMOTION, {"pos": self.mouse_pos}))
        self.speed_control.update(self.mouse_pos)

        if self.current_mode == "pathfinding":
            self.pf_algo_group.update(self.mouse_pos)
            self.pf_tool_group.update(self.mouse_pos)
            for btn in self.pf_action_buttons:
                btn.update(self.mouse_pos)

            # Auto-step pathfinding
            if self.auto_running and not self.pathfinding_done:
                if self.step_delay <= 0:
                    # Instant mode: run all remaining steps immediately in one frame
                    while self.auto_running and not self.pathfinding_done:
                        self._step_pathfinding()
                else:
                    current_time = time.perf_counter()
                    if current_time - self.last_auto_step >= self.step_delay:
                        self._step_pathfinding()
                        self.last_auto_step = current_time

            self.pf_action_buttons[0].set_text("Pause" if self.auto_running else "Run")

        else:
            self.search_algo_group.update(self.mouse_pos)
            for btn in self.search_action_buttons:
                btn.update(self.mouse_pos)
            self.target_input.handle_event(pygame.event.Event(pygame.MOUSEMOTION, {"pos": self.mouse_pos}))

            # Auto-step search
            self.search_visualizer.update_auto()

        # Update HUD metrics
        self._update_hud()

        # FPS calculation
        self.frame_count += 1
        current_time = time.perf_counter()
        if current_time - self.last_fps_update >= 1.0:
            self.current_fps = self.frame_count
            self.frame_count = 0
            self.last_fps_update = current_time

    def _update_hud(self) -> None:
        """Update HUD panel with current metrics."""
        if self.current_mode == "pathfinding":
            metrics = {
                "Algorithm": self.current_algorithm,
                "State": "Running" if self.auto_running else ("Done" if self.pathfinding_done else "Ready"),
                "Path Found": "Yes" if self.path_found else ("No" if self.pathfinding_done else "—"),
                "Speed": self.current_speed,
                "Grid Size": f"{GRID_ROWS}×{GRID_COLS}",
                "FPS": self.current_fps,
            }
            status = []
            if not self.grid.has_valid_start_goal():
                status.append("! Set Start & Goal first")
            elif self.pathfinding_done and not self.path_found:
                status.append("No path found (blocked)")
            elif self.pathfinding_done and self.path_found:
                status.append("Path found!")
            self.hud.set_status(status)
        else:
            m = self.search_visualizer.metrics
            metrics = {
                "Algorithm": self.search_visualizer.algorithm.value,
                "State": self.search_visualizer.state.value.replace("_", " ").title(),
                "Array Size": len(self.search_visualizer.array),
                "Target": m.target_value,
                "Comparisons": m.comparisons,
                "Steps": m.steps,
                "Time (ms)": f"{m.elapsed_time * 1000:.2f}",
                "Result": f"Index {m.found_index}" if m.found else "Not Found",
                "FPS": self.current_fps,
            }
            status = []
            if self.search_visualizer.error_message:
                status.append("! Array must be sorted first" if "sorted" in self.search_visualizer.error_message.lower() else f"! {self.search_visualizer.error_message}")
            elif not self.search_visualizer.is_sorted() and self.search_visualizer.algorithm == SearchAlgorithm.BINARY:
                status.append("! Binary Search needs sorted array")
            self.hud.set_status(status)

        self.hud.set_metrics(metrics)

    def draw(self) -> None:
        """Render everything to the screen."""
        # Clear screen
        self.screen.fill(Colors.BACKGROUND)

        # Draw tab bar
        self.tab_bar.draw(self.screen)

        # Draw mode-specific content
        if self.current_mode == "pathfinding":
            self._draw_pathfinding_mode()
        else:
            self._draw_search_mode()

        # Draw HUD panels (always visible)
        self.hud.draw(self.screen)
        self.algo_info.draw(self.screen)
        self.legend.draw(self.screen)

        # Draw shortcuts hint at bottom
        self._draw_shortcuts()

        # Draw speed control
        self.speed_control.draw(self.screen)

        # Update display
        pygame.display.flip()

    def _draw_pathfinding_mode(self) -> None:
        """Draw pathfinding mode UI."""
        # Draw grid
        self.grid.draw(self.screen)

        # Draw algorithm buttons
        for btn in self.pf_algorithm_buttons:
            btn.draw(self.screen)

        # Draw grid tool buttons
        for btn in self.pf_tool_buttons:
            btn.draw(self.screen)

        # Draw action buttons
        for btn in self.pf_action_buttons:
            btn.draw(self.screen)

    def _draw_search_mode(self) -> None:
        """Draw search mode UI."""
        # Draw search visualizer
        self.search_visualizer.draw(self.screen)

        # Draw algorithm buttons
        for btn in self.search_algo_buttons:
            btn.draw(self.screen)

        # Draw action buttons
        for btn in self.search_action_buttons:
            btn.draw(self.screen)

        # Draw target input label beside input box
        target_label_font = pygame.font.SysFont('consolas', FONT_SMALL)
        label_surf = target_label_font.render("Target Value:", True, Colors.TEXT_SECONDARY)
        self.screen.blit(label_surf, (self.target_input.rect.x - label_surf.get_width() - 10,
                                      self.target_input.rect.centery - label_surf.get_height() // 2))
        self.target_input.draw(self.screen)

    def _draw_shortcuts(self) -> None:
        """Draw keyboard shortcuts hint at bottom."""
        font = pygame.font.SysFont('consolas', FONT_SMALL)
        y = WINDOW_HEIGHT - 61
        x = 20
        for line in self.shortcuts_hint:
            text_surf = font.render(line, True, Colors.TEXT_MUTED)
            self.screen.blit(text_surf, (x, y))
            y += 18

    def run(self) -> None:
        """Main application loop."""
        print("Starting Interactive Pathfinding & Algorithm Visualizer")
        print("=" * 60)
        print("Controls:")
        print("  SPACE       - Run/Pause")
        print("  S           - Single Step")
        print("  R           - Reset")
        print("  C           - Clear Walls (Pathfinding)")
        print("  M           - Random Maze (Pathfinding)")
        print("  P           - Perfect Maze (Pathfinding)")
        print("  1/2/3       - Set Start/Goal/Wall mode (Pathfinding)")
        print("  Q/W/E/F     - Slow/Medium/Fast/Instant speed")
        print("  Ctrl+1/2    - Switch Tabs")
        print("=" * 60)

        self._update_algorithm_info()

        try:
            while self.running:
                self.handle_events()
                self.update()
                self.draw()
                self.clock.tick(FPS)
        except Exception as e:
            print(f"Fatal error: {e}")
            traceback.print_exc()
        finally:
            pygame.quit()
            sys.exit(0)


def main() -> None:
    """Entry point."""
    # Ensure we're in the right directory for imports
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    app = Application()
    app.run()


if __name__ == "__main__":
    main()