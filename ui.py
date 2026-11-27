"""
Reusable UI components for the visualizer: Buttons, HUD panels, tabs, and status displays.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Optional, List, Tuple, Dict, Any
import pygame

from config import (
    Colors, FONT_SMALL, FONT_MEDIUM, FONT_LARGE, FONT_HUD,
    TAB_HEIGHT, TAB_FONT_SIZE,
)


@dataclass
class Button:
    """
    A clickable button with hover/active states.

    Attributes:
        rect: Button rectangle (x, y, width, height)
        text: Button label
        callback: Function to call when clicked
        enabled: Whether button is interactive
        toggle: Whether button acts as a toggle
        toggled: Current toggle state
    """
    rect: pygame.Rect
    text: str
    callback: Optional[Callable[[], None]] = None
    enabled: bool = True
    toggle: bool = False
    toggled: bool = False
    font_size: int = FONT_MEDIUM
    _font: Optional[pygame.font.Font] = field(default=None, init=False, repr=False)
    _hovered: bool = field(default=False, init=False, repr=False)
    _pressed: bool = field(default=False, init=False, repr=False)

    def __post_init__(self) -> None:
        """Initialize font after creation."""
        self._font = pygame.font.SysFont('consolas', self.font_size, bold=True)
        if not self._font:
            self._font = pygame.font.Font(None, self.font_size)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Process a pygame event.
        Returns True if the event was consumed by this button.
        """
        if not self.enabled:
            return False

        if event.type == pygame.MOUSEMOTION:
            self._hovered = self.rect.collidepoint(event.pos)
            return self._hovered

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self._pressed = True
                return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self._pressed and self.rect.collidepoint(event.pos):
                self._pressed = False
                if self.toggle:
                    self.toggled = not self.toggled
                if self.callback:
                    self.callback()
                return True
            self._pressed = False

        return False

    def update(self, mouse_pos: Tuple[int, int]) -> None:
        """Update hover state from mouse position (call each frame)."""
        self._hovered = self.rect.collidepoint(mouse_pos)

    def draw(self, surface: pygame.Surface) -> None:
        """Render the button to the surface."""
        # Determine colors based on state
        if not self.enabled:
            bg_color = Colors.BTN_DISABLED
            text_color = Colors.BTN_TEXT_DISABLED
            border_color = Colors.PANEL_BORDER
        elif self._pressed or self.toggled:
            bg_color = Colors.BTN_ACTIVE
            text_color = Colors.BTN_TEXT
            border_color = Colors.BTN_ACTIVE
        elif self._hovered:
            bg_color = Colors.BTN_HOVER
            text_color = Colors.BTN_TEXT
            border_color = Colors.BTN_HOVER
        else:
            bg_color = Colors.BTN_DEFAULT
            text_color = Colors.BTN_TEXT
            border_color = Colors.PANEL_BORDER

        # Draw button background
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=6)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=6)

        # Draw text
        text_surf = self._font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def set_text(self, text: str) -> None:
        """Update button text."""
        self.text = text

    def set_enabled(self, enabled: bool) -> None:
        """Enable or disable the button."""
        self.enabled = enabled
        if not enabled:
            self._hovered = False
            self._pressed = False


class ButtonGroup:
    """Manages a group of mutually exclusive toggle buttons (radio button behavior)."""

    def __init__(self, buttons: List[Button], allow_none: bool = False):
        self.buttons = buttons
        self.allow_none = allow_none
        self._enforce_single_selection()

    def _enforce_single_selection(self) -> None:
        """Ensure only one button is toggled."""
        toggled = [b for b in self.buttons if b.toggled]
        if len(toggled) > 1:
            for b in toggled[1:]:
                b.toggled = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Pass event to all buttons, enforce single selection."""
        if event.type == pygame.MOUSEMOTION:
            any_hovered = False
            for btn in self.buttons:
                if btn.handle_event(event):
                    any_hovered = True
            return any_hovered

        for btn in self.buttons:
            was_pressed = btn._pressed
            was_toggled = btn.toggled
            if btn.handle_event(event):
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and was_pressed:
                    if self.allow_none and was_toggled:
                        for b in self.buttons:
                            b.toggled = False
                    else:
                        self.set_selected(btn)
                else:
                    self._enforce_single_selection()
                return True
        return False

    def update(self, mouse_pos: Tuple[int, int]) -> None:
        """Update all buttons."""
        for btn in self.buttons:
            btn.update(mouse_pos)

    def draw(self, surface: pygame.Surface) -> None:
        """Draw all buttons."""
        for btn in self.buttons:
            btn.draw(surface)

    def get_selected(self) -> Optional[Button]:
        """Get the currently selected button."""
        for btn in self.buttons:
            if btn.toggled:
                return btn
        return None

    def set_selected(self, button: Button) -> None:
        """Programmatically select a button."""
        for btn in self.buttons:
            btn.toggled = (btn is button)


@dataclass
class Tab:
    """A single tab in a tab bar."""
    text: str
    key: str  # Unique identifier
    rect: pygame.Rect
    active: bool = False
    _hovered: bool = False
    _font: Optional[pygame.font.Font] = field(default=None, init=False, repr=False)

    def __post_init__(self) -> None:
        self._font = pygame.font.SysFont('consolas', TAB_FONT_SIZE, bold=True)
        if not self._font:
            self._font = pygame.font.Font(None, TAB_FONT_SIZE)


class TabBar:
    """Horizontal tab bar for switching modes."""

    def __init__(self, tabs: List[Tab], x: int = 0, y: int = 0, width: int = 1200, height: int = TAB_HEIGHT):
        self.tabs = tabs
        self.rect = pygame.Rect(x, y, width, height)
        self.active_key: Optional[str] = tabs[0].key if tabs else None
        self._update_tab_rects()

    def _update_tab_rects(self) -> None:
        """Calculate tab rectangles based on available width."""
        if not self.tabs:
            return
        tab_width = self.rect.width // len(self.tabs)
        for i, tab in enumerate(self.tabs):
            tab.rect = pygame.Rect(
                self.rect.x + i * tab_width,
                self.rect.y,
                tab_width,
                self.rect.height
            )
            tab.active = (tab.key == self.active_key)

    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events on tabs."""
        if event.type == pygame.MOUSEMOTION:
            for tab in self.tabs:
                tab._hovered = tab.rect.collidepoint(event.pos)
            return any(tab._hovered for tab in self.tabs)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for tab in self.tabs:
                if tab.rect.collidepoint(event.pos):
                    self.set_active(tab.key)
                    return True

        return False

    def set_active(self, key: str) -> bool:
        """Set the active tab by key. Returns True if changed."""
        if key != self.active_key:
            self.active_key = key
            for tab in self.tabs:
                tab.active = (tab.key == key)
            return True
        return False

    def get_active(self) -> Optional[str]:
        """Get the active tab key."""
        return self.active_key

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the tab bar."""
        # Background
        pygame.draw.rect(surface, Colors.PANEL_BG, self.rect)
        pygame.draw.line(surface, Colors.PANEL_BORDER,
                        (self.rect.left, self.rect.bottom),
                        (self.rect.right, self.rect.bottom), 2)

        for tab in self.tabs:
            if tab.active:
                bg_color = Colors.TAB_ACTIVE
                text_color = Colors.TAB_TEXT
                # Active tab indicator
                pygame.draw.rect(surface, bg_color, tab.rect)
                pygame.draw.line(surface, Colors.TAB_ACTIVE,
                               (tab.rect.left, tab.rect.bottom),
                               (tab.rect.right, tab.rect.bottom), 3)
            elif tab._hovered:
                bg_color = Colors.TAB_HOVER
                text_color = Colors.TAB_TEXT
                pygame.draw.rect(surface, bg_color, tab.rect)
            else:
                bg_color = Colors.TAB_INACTIVE
                text_color = Colors.TAB_TEXT_MUTED
                pygame.draw.rect(surface, bg_color, tab.rect)

            # Tab text
            text_surf = tab._font.render(tab.text, True, text_color)
            text_rect = text_surf.get_rect(center=tab.rect.center)
            surface.blit(text_surf, text_rect)


class HUDPanel:
    """
    Heads-Up Display panel showing metrics, status, and controls.
    """

    def __init__(self, x: int, y: int, width: int, height: int, title: str = "HUD"):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.metrics: Dict[str, Any] = {}
        self.status_lines: List[str] = []
        self._font_title: Optional[pygame.font.Font] = None
        self._font_label: Optional[pygame.font.Font] = None
        self._font_value: Optional[pygame.font.Font] = None
        self._font_status: Optional[pygame.font.Font] = None
        self._init_fonts()

    def _init_fonts(self) -> None:
        self._font_title = pygame.font.SysFont('consolas', FONT_HUD + 2, bold=True)
        self._font_label = pygame.font.SysFont('consolas', FONT_HUD)
        self._font_value = pygame.font.SysFont('consolas', FONT_HUD, bold=True)
        self._font_status = pygame.font.SysFont('consolas', FONT_SMALL)
        for f in [self._font_title, self._font_label, self._font_value, self._font_status]:
            if not f:
                f = pygame.font.Font(None, FONT_HUD)

    def set_metric(self, key: str, value: Any) -> None:
        """Set a metric value."""
        self.metrics[key] = value

    def set_metrics(self, metrics: Dict[str, Any]) -> None:
        """Set multiple metrics at once."""
        self.metrics = dict(metrics)

    def set_status(self, lines: List[str]) -> None:
        """Set status lines."""
        self.status_lines = lines

    def add_status(self, line: str) -> None:
        """Add a status line."""
        self.status_lines.append(line)

    def clear_status(self) -> None:
        self.status_lines.clear()

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the HUD panel."""
        # Background
        pygame.draw.rect(surface, Colors.HUD_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, Colors.HUD_BORDER, self.rect, 2, border_radius=8)

        y = self.rect.y + 10
        padding = 15

        # Title
        if self.title:
            title_surf = self._font_title.render(self.title, True, Colors.TEXT_PRIMARY)
            surface.blit(title_surf, (self.rect.x + padding, y))
            y += title_surf.get_height() + 8

            # Separator
            pygame.draw.line(surface, Colors.HUD_BORDER,
                           (self.rect.x + padding, y),
                           (self.rect.right - padding, y), 1)
            y += 8

        # Metrics
        for key, value in self.metrics.items():
            if y + 20 > self.rect.bottom - 10:
                break

            label_surf = self._font_label.render(f"{key}:", True, Colors.METRIC_LABEL)
            surface.blit(label_surf, (self.rect.x + padding, y))

            # Color code values
            value_color = Colors.METRIC_VALUE
            if isinstance(value, (int, float)):
                if value == 0:
                    value_color = Colors.METRIC_WARN
            elif isinstance(value, str):
                lower_val = value.lower()
                if "not found" in lower_val or "fail" in lower_val or "error" in lower_val:
                    value_color = Colors.METRIC_BAD
                elif "found" in lower_val or "success" in lower_val:
                    value_color = Colors.METRIC_GOOD

            value_surf = self._font_value.render(str(value), True, value_color)
            surface.blit(value_surf, (self.rect.right - padding - value_surf.get_width(), y))

            y += 20

        # Status lines (word-wrapped to stay inside panel bounds)
        if self.status_lines:
            y += 5
            max_width = self.rect.width - 2 * padding
            for raw_line in self.status_lines:
                words = raw_line.split()
                line = ""
                for word in words:
                    test_line = f"{line} {word}".strip()
                    if self._font_status.render(test_line, True, Colors.TEXT_SECONDARY).get_width() > max_width and line:
                        if y + 16 > self.rect.bottom - 10:
                            break
                        status_surf = self._font_status.render(line, True, Colors.METRIC_WARN)
                        surface.blit(status_surf, (self.rect.x + padding, y))
                        y += 16
                        line = word
                    else:
                        line = test_line
                if line and y + 16 <= self.rect.bottom - 10:
                    status_surf = self._font_status.render(line, True, Colors.METRIC_WARN)
                    surface.blit(status_surf, (self.rect.x + padding, y))
                    y += 16


class AlgorithmInfoPanel:
    """Panel showing detailed information about the selected algorithm."""

    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.algorithm: str = ""
        self.info: Dict = {}
        self._font_title: Optional[pygame.font.Font] = None
        self._font_body: Optional[pygame.font.Font] = None
        self._font_small: Optional[pygame.font.Font] = None
        self._init_fonts()

    def _init_fonts(self) -> None:
        self._font_title = pygame.font.SysFont('consolas', FONT_MEDIUM, bold=True)
        self._font_body = pygame.font.SysFont('consolas', FONT_HUD)
        self._font_small = pygame.font.SysFont('consolas', FONT_SMALL)
        for f in [self._font_title, self._font_body, self._font_small]:
            if not f:
                f = pygame.font.Font(None, FONT_HUD)

    def set_algorithm(self, name: str, info: Dict) -> None:
        """Set the algorithm to display info for."""
        self.algorithm = name
        self.info = info

    def draw(self, surface: pygame.Surface) -> None:
        """Draw the algorithm info panel."""
        pygame.draw.rect(surface, Colors.HUD_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, Colors.HUD_BORDER, self.rect, 2, border_radius=8)

        y = self.rect.y + 12
        padding = 15
        line_height = 20

        if not self.info:
            return

        # Algorithm name
        name_surf = self._font_title.render(self.info.get('name', self.algorithm), True, Colors.TEXT_PRIMARY)
        surface.blit(name_surf, (self.rect.x + padding, y))
        y += line_height + 4

        # Separator
        pygame.draw.line(surface, Colors.HUD_BORDER,
                        (self.rect.x + padding, y),
                        (self.rect.right - padding, y), 1)
        y += 8

        # Complexity info
        complexity_items = [
            ("Time Complexity", self.info.get('time_complexity', 'N/A')),
            ("Space Complexity", self.info.get('space_complexity', 'N/A')),
            ("Optimal", "Yes" if self.info.get('optimal', False) else "No"),
            ("Complete", "Yes" if self.info.get('complete', False) else "No"),
        ]

        for label, value in complexity_items:
            label_surf = self._font_body.render(f"{label}:", True, Colors.METRIC_LABEL)
            surface.blit(label_surf, (self.rect.x + padding, y))

            value_color = Colors.METRIC_GOOD if value == "Yes" else (Colors.METRIC_BAD if value == "No" else Colors.METRIC_VALUE)
            value_surf = self._font_body.render(str(value), True, value_color)
            surface.blit(value_surf, (self.rect.right - padding - value_surf.get_width(), y))

            y += line_height

        y += 4

        # Description
        desc = self.info.get('description', '')
        if desc:
            desc_surf = self._font_small.render("Description:", True, Colors.TEXT_SECONDARY)
            surface.blit(desc_surf, (self.rect.x + padding, y))
            y += 18

            # Word wrap description
            words = desc.split()
            line = ""
            for word in words:
                test_line = line + word + " "
                test_surf = self._font_small.render(test_line, True, Colors.TEXT_SECONDARY)
                if test_surf.get_width() > self.rect.width - 2 * padding:
                    # Draw current line
                    line_surf = self._font_small.render(line, True, Colors.TEXT_SECONDARY)
                    surface.blit(line_surf, (self.rect.x + padding, y))
                    y += 16
                    line = word + " "
                else:
                    line = test_line

            if line:
                line_surf = self._font_small.render(line, True, Colors.TEXT_SECONDARY)
                surface.blit(line_surf, (self.rect.x + padding, y))


class SpeedControl:
    """Speed preset selector with buttons."""

    def __init__(self, x: int, y: int, callback: Callable[[str], None]):
        self.callback = callback
        self.current = "Medium"
        self.buttons: List[Button] = []

        # Create buttons for each speed preset
        from config import AnimationSpeed
        button_width = 80
        button_height = 30
        spacing = 5

        for i, (name, delay) in enumerate(AnimationSpeed.PRESETS.items()):
            btn = Button(
                rect=pygame.Rect(x + i * (button_width + spacing), y, button_width, button_height),
                text=name,
                callback=lambda n=name: self._on_speed_change(n),
                toggle=True,
                font_size=FONT_SMALL,
            )
            btn.toggled = (name == self.current)
            self.buttons.append(btn)

    def _on_speed_change(self, name: str) -> None:
        self.current = name
        for btn in self.buttons:
            btn.toggled = (btn.text == name)
        self.callback(name)

    def get_delay(self) -> float:
        """Get the current delay in seconds."""
        from config import AnimationSpeed
        return AnimationSpeed.PRESETS.get(self.current, AnimationSpeed.MEDIUM)

    def handle_event(self, event: pygame.event.Event) -> bool:
        for btn in self.buttons:
            if btn.handle_event(event):
                return True
        return False

    def update(self, mouse_pos: Tuple[int, int]) -> None:
        for btn in self.buttons:
            btn.update(mouse_pos)

    def draw(self, surface: pygame.Surface) -> None:
        for btn in self.buttons:
            btn.draw(surface)


class LegendPanel:
    """Color legend for grid cell types."""

    def __init__(self, x: int, y: int, width: int = 200):
        self.rect = pygame.Rect(x, y, width, 200)
        self._font: Optional[pygame.font.Font] = None
        self._init_fonts()

        # Legend items: (label, color)
        self.items = [
            ("Start", Colors.CELL_START),
            ("Goal", Colors.CELL_GOAL),
            ("Wall", Colors.CELL_WALL),
            ("Visited", Colors.CELL_VISITED),
            ("Frontier", Colors.CELL_FRONTIER),
            ("Path", Colors.CELL_PATH),
            ("Current", Colors.CELL_CURRENT),
            ("Empty", Colors.CELL_EMPTY),
        ]

    def _init_fonts(self) -> None:
        self._font = pygame.font.SysFont('consolas', FONT_SMALL)
        if not self._font:
            self._font = pygame.font.Font(None, FONT_SMALL)

    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, Colors.HUD_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, Colors.HUD_BORDER, self.rect, 2, border_radius=8)

        y = self.rect.y + 10
        padding = 12
        box_size = 16
        spacing = 24

        for label, color in self.items:
            # Color box
            box_rect = pygame.Rect(self.rect.x + padding, y + 2, box_size, box_size)
            pygame.draw.rect(surface, color, box_rect, border_radius=3)
            pygame.draw.rect(surface, Colors.PANEL_BORDER, box_rect, 1, border_radius=3)

            # Label
            text_surf = self._font.render(label, True, Colors.TEXT_PRIMARY)
            surface.blit(text_surf, (self.rect.x + padding + box_size + 8, y))

            y += spacing


class InputBox:
    """Simple text input box for numeric values."""

    def __init__(self, x: int, y: int, width: int, height: int, initial_text: str = "",
                 numeric_only: bool = True, callback: Optional[Callable[[str], None]] = None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = initial_text
        self.numeric_only = numeric_only
        self.callback = callback
        self.active = False
        self._font: Optional[pygame.font.Font] = None
        self._init_fonts()

    def _init_fonts(self) -> None:
        self._font = pygame.font.SysFont('consolas', FONT_MEDIUM)
        if not self._font:
            self._font = pygame.font.Font(None, FONT_MEDIUM)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            was_active = self.active
            self.active = self.rect.collidepoint(event.pos)
            if was_active and not self.active and self.callback:
                self.callback(self.text)
            return self.active

        if event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                self.active = False
                if self.callback:
                    self.callback(self.text)
                return True
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                if self.callback:
                    self.callback(self.text)
                return True
            elif event.key == pygame.K_ESCAPE:
                self.active = False
                return True
            else:
                char = event.unicode
                if not char:
                    return True
                if self.numeric_only and not char.isdigit() and (char != '-' or self.text != ''):
                    return True
                if len(self.text) < 10:  # Max length
                    self.text += char
                    if self.callback:
                        self.callback(self.text)
                return True

        return False

    def draw(self, surface: pygame.Surface) -> None:
        bg_color = Colors.BTN_HOVER if self.active else Colors.BTN_DEFAULT
        border_color = Colors.BTN_ACTIVE if self.active else Colors.PANEL_BORDER

        pygame.draw.rect(surface, bg_color, self.rect, border_radius=4)
        pygame.draw.rect(surface, border_color, self.rect, 2, border_radius=4)

        # Text
        display_text = self.text if self.text else "0"
        text_color = Colors.TEXT_PRIMARY if self.text else Colors.TEXT_MUTED
        text_surf = self._font.render(display_text, True, text_color)
        text_rect = text_surf.get_rect(midleft=(self.rect.x + 10, self.rect.centery))
        surface.blit(text_surf, text_rect)

        # Cursor
        if self.active:
            cursor_x = text_rect.right + 2
            pygame.draw.line(surface, Colors.TEXT_PRIMARY,
                           (cursor_x, self.rect.y + 6),
                           (cursor_x, self.rect.bottom - 6), 2)

    def get_value(self) -> int:
        """Get the current value as integer."""
        try:
            return int(self.text) if self.text else 0
        except ValueError:
            return 0

    def set_value(self, value: int) -> None:
        """Set the value."""
        self.text = str(value)


def create_button_row(buttons_config: List[Tuple[str, Callable]], x: int, y: int,
                      width: int = 120, height: int = 35, spacing: int = 10) -> List[Button]:
    """Helper to create a horizontal row of buttons."""
    buttons = []
    for i, (text, callback) in enumerate(buttons_config):
        btn = Button(
            rect=pygame.Rect(x + i * (width + spacing), y, width, height),
            text=text,
            callback=callback,
            font_size=FONT_SMALL,
        )
        buttons.append(btn)
    return buttons