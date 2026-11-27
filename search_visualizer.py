"""
Search Visualizer for Linear Search and Binary Search algorithms.
Provides step-by-step visualization with metrics tracking.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Generator, Tuple, Callable
import time
import random
import pygame

from config import (
    SEARCH_ARRAY_SIZE, SEARCH_ARRAY_MIN_VAL, SEARCH_ARRAY_MAX_VAL,
    SEARCH_BOX_WIDTH, SEARCH_BOX_HEIGHT, SEARCH_BOX_SPACING,
    SEARCH_COLS, SEARCH_ROW_SPACING,
    SEARCH_START_X, SEARCH_START_Y, SEARCH_FONT_SIZE, SEARCH_INDEX_FONT_SIZE,
    Colors,
)


class SearchAlgorithm(Enum):
    LINEAR = "Linear Search"
    BINARY = "Binary Search"


class SearchState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    FOUND = "found"
    NOT_FOUND = "not_found"
    ERROR = "error"


@dataclass
class ArrayElement:
    """Represents a single element in the search array."""
    value: int
    index: int
    state: str = "normal"  # normal, current, comparing, found, sorted, checked

    def get_color(self) -> Tuple[int, int, int]:
        """Get color based on current state."""
        color_map = {
            "normal": Colors.ARRAY_EMPTY,
            "current": Colors.ARRAY_CURRENT,
            "comparing": Colors.ARRAY_COMPARING,
            "found": Colors.ARRAY_FOUND,
            "sorted": Colors.ARRAY_SORTED,
            "checked": (80, 85, 95),
        }
        return color_map.get(self.state, Colors.ARRAY_EMPTY)


@dataclass
class SearchMetrics:
    """Tracks performance metrics for search operations."""
    comparisons: int = 0
    elapsed_time: float = 0.0
    steps: int = 0
    array_size: int = 0
    target_value: int = 0
    found: bool = False
    found_index: int = -1

    def reset(self) -> None:
        self.comparisons = 0
        self.elapsed_time = 0.0
        self.steps = 0
        self.found = False
        self.found_index = -1


class SearchVisualizer:
    """
    Visualizes Linear Search and Binary Search algorithms step by step.
    Tracks comparisons, time, and provides generator-based stepping.
    """

    def __init__(self, array_size: int = SEARCH_ARRAY_SIZE):
        self.array_size = array_size
        self.array: List[ArrayElement] = []
        self.target_value: int = 0
        self.algorithm: SearchAlgorithm = SearchAlgorithm.LINEAR
        self.state: SearchState = SearchState.IDLE
        self.metrics = SearchMetrics()
        self.generator: Optional[Generator] = None
        self.auto_step: bool = False
        self.step_delay: float = 0.5  # seconds between auto steps
        self.last_step_time: float = 0.0
        self.error_message: str = ""
        self._font: Optional[pygame.font.Font] = None
        self._index_font: Optional[pygame.font.Font] = None
        self._init_fonts()
        self.generate_random_array()

    def _init_fonts(self) -> None:
        """Initialize pygame fonts."""
        try:
            self._font = pygame.font.SysFont('consolas', SEARCH_FONT_SIZE, bold=True)
            self._index_font = pygame.font.SysFont('consolas', SEARCH_INDEX_FONT_SIZE)
        except Exception:
            self._font = pygame.font.Font(None, SEARCH_FONT_SIZE)
            self._index_font = pygame.font.Font(None, SEARCH_INDEX_FONT_SIZE)

    def generate_random_array(self, sorted: bool = False, seed: Optional[int] = None) -> None:
        """
        Generate a new random array.

        Args:
            sorted: If True, generate a sorted array
            seed: Random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)

        values = [random.randint(SEARCH_ARRAY_MIN_VAL, SEARCH_ARRAY_MAX_VAL)
                  for _ in range(self.array_size)]

        if sorted:
            values.sort()

        self.array = [
            ArrayElement(value=val, index=i, state="sorted" if sorted else "normal")
            for i, val in enumerate(values)
        ]
        self.reset_search()

    def set_array(self, values: List[int]) -> None:
        """Set array from a list of values."""
        self.array = [ArrayElement(value=val, index=i) for i, val in enumerate(values)]
        self.array_size = len(values)
        self.reset_search()

    def set_target(self, value: int) -> None:
        """Set the target value to search for."""
        self.target_value = value
        self.metrics.target_value = value

    def reset_search(self) -> None:
        """Reset search state but keep the array."""
        self.state = SearchState.IDLE
        self.generator = None
        self.metrics.reset()
        self.metrics.array_size = len(self.array)
        self.error_message = ""
        for elem in self.array:
            elem.state = "normal"

    def is_sorted(self) -> bool:
        """Check if the array is sorted in ascending order."""
        return all(self.array[i].value <= self.array[i + 1].value
                   for i in range(len(self.array) - 1))

    def sort_array(self) -> None:
        """Sort the array in place."""
        values = [elem.value for elem in self.array]
        values.sort()
        for i, val in enumerate(values):
            self.array[i].value = val
            self.array[i].state = "sorted"
        self.reset_search()

    def start_search(self, algorithm: SearchAlgorithm) -> bool:
        """
        Start a search with the given algorithm.
        Returns True if started successfully, False if error.
        """
        self.algorithm = algorithm
        self.reset_search()

        # Validate for binary search
        if algorithm == SearchAlgorithm.BINARY and not self.is_sorted():
            self.state = SearchState.ERROR
            self.error_message = "Binary Search requires a sorted array! Click 'Sort Array' first."
            return False

        if not self.array:
            self.state = SearchState.ERROR
            self.error_message = "Array is empty!"
            return False

        self.state = SearchState.RUNNING
        self.metrics.array_size = len(self.array)
        self.metrics.target_value = self.target_value

        if algorithm == SearchAlgorithm.LINEAR:
            self.generator = self._linear_search_generator()
        else:
            self.generator = self._binary_search_generator()

        self.last_step_time = time.perf_counter()
        return True

    def step(self) -> bool:
        """
        Execute one step of the search.
        Returns True if search continues, False if done.
        """
        if self.state != SearchState.RUNNING or not self.generator:
            return False

        try:
            next(self.generator)
            self.metrics.steps += 1
            return self.state == SearchState.RUNNING
        except StopIteration:
            return False

    def update_auto(self) -> None:
        """Update auto-stepping based on delay."""
        if not self.auto_step or self.state != SearchState.RUNNING:
            return

        if self.step_delay <= 0:
            while self.auto_step and self.state == SearchState.RUNNING:
                self.step()
            return

        current_time = time.perf_counter()
        if current_time - self.last_step_time >= self.step_delay:
            self.step()
            self.last_step_time = current_time

    def _linear_search_generator(self) -> Generator[None, None, None]:
        """Generator for Linear Search visualization."""
        start_time = time.perf_counter()

        for i, elem in enumerate(self.array):
            if self.state != SearchState.RUNNING:
                break

            # Highlight current element
            elem.state = "current"
            self.metrics.comparisons += 1

            yield  # Pause for visualization

            # Check if found
            if elem.value == self.target_value:
                elem.state = "found"
                self.metrics.found = True
                self.metrics.found_index = i
                self.metrics.elapsed_time = time.perf_counter() - start_time
                self.state = SearchState.FOUND
                yield
                return

            # Mark as checked
            elem.state = "checked"
            yield

        # Not found
        self.metrics.elapsed_time = time.perf_counter() - start_time
        self.state = SearchState.NOT_FOUND

    def _binary_search_generator(self) -> Generator[None, None, None]:
        """Generator for Binary Search visualization."""
        start_time = time.perf_counter()
        low = 0
        high = len(self.array) - 1

        # Show initial bounds
        if low < len(self.array):
            self.array[low].state = "comparing"
        if high < len(self.array) and high != low:
            self.array[high].state = "comparing"
        yield

        while low <= high:
            if self.state != SearchState.RUNNING:
                break

            mid = (low + high) // 2

            # Reset previous comparing states
            for elem in self.array:
                if elem.state == "comparing":
                    elem.state = "checked"

            # Highlight current mid
            self.array[mid].state = "current"
            self.metrics.comparisons += 1

            yield  # Pause for visualization

            if self.array[mid].value == self.target_value:
                self.array[mid].state = "found"
                self.metrics.found = True
                self.metrics.found_index = mid
                self.metrics.elapsed_time = time.perf_counter() - start_time
                self.state = SearchState.FOUND
                yield
                return

            elif self.array[mid].value < self.target_value:
                # Search right half
                low = mid + 1
            else:
                # Search left half
                high = mid - 1

            # Show new bounds
            if low <= high:
                if low < len(self.array):
                    self.array[low].state = "comparing"
                if high < len(self.array) and high != low:
                    self.array[high].state = "comparing"
            yield

        # Not found
        self.metrics.elapsed_time = time.perf_counter() - start_time
        self.state = SearchState.NOT_FOUND

    def get_element_rect(self, index: int) -> pygame.Rect:
        """Get the screen rectangle for an array element (supports multi-row wrapping)."""
        row = index // SEARCH_COLS
        col = index % SEARCH_COLS
        x = SEARCH_START_X + col * (SEARCH_BOX_WIDTH + SEARCH_BOX_SPACING)
        y = SEARCH_START_Y + row * (SEARCH_BOX_HEIGHT + SEARCH_ROW_SPACING)
        return pygame.Rect(x, y, SEARCH_BOX_WIDTH, SEARCH_BOX_HEIGHT)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the search array visualization."""
        if not self._font or not self._index_font:
            self._init_fonts()

        cols = min(max(self.array_size, 1), SEARCH_COLS)
        rows = max(1, (self.array_size + SEARCH_COLS - 1) // SEARCH_COLS)
        total_width = cols * (SEARCH_BOX_WIDTH + SEARCH_BOX_SPACING) - SEARCH_BOX_SPACING
        total_height = rows * SEARCH_BOX_HEIGHT + (rows - 1) * SEARCH_ROW_SPACING

        bg_rect = pygame.Rect(
            SEARCH_START_X - 15,
            SEARCH_START_Y - 15,
            total_width + 30,
            total_height + 70
        )

        # Draw array background
        if self.array:
            pygame.draw.rect(surface, Colors.ARRAY_BG, bg_rect, border_radius=8)
            pygame.draw.rect(surface, Colors.PANEL_BORDER, bg_rect, 2, border_radius=8)

        # Draw each element
        for i, elem in enumerate(self.array):
            rect = self.get_element_rect(i)
            color = elem.get_color()

            # Draw box
            pygame.draw.rect(surface, color, rect, border_radius=4)
            pygame.draw.rect(surface, Colors.PANEL_BORDER, rect, 2, border_radius=4)

            # Draw value
            value_text = self._font.render(str(elem.value), True, Colors.TEXT_PRIMARY)
            value_rect = value_text.get_rect(center=rect.center)
            surface.blit(value_text, value_rect)

            # Draw index below
            index_text = self._index_font.render(str(i), True, Colors.TEXT_MUTED)
            index_rect = index_text.get_rect(
                midtop=(rect.centerx, rect.bottom + 3)
            )
            surface.blit(index_text, index_rect)

        # Draw target value indicator inside container bottom
        target_text = self._font.render(f"Target: {self.target_value}", True, Colors.TEXT_PRIMARY)
        target_rect = target_text.get_rect(
            midtop=(bg_rect.centerx, SEARCH_START_Y + total_height + 24)
        )
        surface.blit(target_text, target_rect)

        # Draw error message if any
        if self.error_message:
            error_font = pygame.font.SysFont('consolas', 14)
            error_text = error_font.render(self.error_message, True, Colors.METRIC_BAD)
            error_rect = error_text.get_rect(
                midtop=(bg_rect.centerx, bg_rect.bottom + 12)
            )
            surface.blit(error_text, error_rect)

    def draw_metrics(self, surface: pygame.Surface, x: int, y: int, width: int) -> None:
        """Draw search metrics panel."""
        if not self._font:
            self._init_fonts()

        panel_rect = pygame.Rect(x, y, width, 160)
        pygame.draw.rect(surface, Colors.HUD_BG, panel_rect, border_radius=8)
        pygame.draw.rect(surface, Colors.HUD_BORDER, panel_rect, 2, border_radius=8)

        metrics = [
            ("Algorithm", self.algorithm.value),
            ("State", self.state.value.replace("_", " ").title()),
            ("Array Size", str(self.metrics.array_size)),
            ("Target", str(self.metrics.target_value)),
            ("Comparisons", str(self.metrics.comparisons)),
            ("Steps", str(self.metrics.steps)),
            ("Time", f"{self.metrics.elapsed_time * 1000:.2f} ms"),
            ("Result", f"Found at index {self.metrics.found_index}" if self.metrics.found else "Not Found"),
        ]

        label_font = pygame.font.SysFont('consolas', 12)
        value_font = pygame.font.SysFont('consolas', 13, bold=True)

        for i, (label, value) in enumerate(metrics):
            ly = y + 10 + i * 18
            # Label
            label_surf = label_font.render(label + ":", True, Colors.METRIC_LABEL)
            surface.blit(label_surf, (x + 15, ly))
            # Value
            value_color = Colors.METRIC_GOOD if self.metrics.found and "Found" in label else Colors.METRIC_VALUE
            if "Not Found" in value:
                value_color = Colors.METRIC_BAD
            value_surf = value_font.render(value, True, value_color)
            surface.blit(value_surf, (x + width - value_surf.get_width() - 15, ly))