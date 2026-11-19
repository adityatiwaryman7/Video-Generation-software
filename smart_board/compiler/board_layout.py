"""
Board Layout Manager for Smart Board Engine
Manages 2D virtual coordinate space, zone reservation, line wrapping, and progressive vertical slots.
"""

from typing import Tuple, List, Optional
import numpy as np

class BoardLayoutManager:
    """
    Manages layout in Manim's 16:9 coordinate space (x in [-7.1, 7.1], y in [-4.0, 4.0]).
    """
    def __init__(self, mode: str = "split"):
        # mode: 'split' (left work, right diagram) or 'full' (full-width board)
        self.mode = mode
        self.current_left_y = 2.0
        self.current_right_y = 2.0
        self.left_step_count = 0
        self.max_left_steps = 5

    def get_header_position(self) -> np.ndarray:
        return np.array([0.0, 3.3, 0.0])

    def get_next_left_slot(self, font_size: int = 36) -> np.ndarray:
        """
        Returns position for next equation/text step on the left working area.
        """
        spacing = 0.9 if font_size >= 36 else 0.7
        pos = np.array([-3.2, self.current_left_y, 0.0])
        self.current_left_y -= spacing
        self.left_step_count += 1
        return pos

    def get_diagram_center(self) -> np.ndarray:
        """
        Returns center coordinates for right-hand diagram / circuit / illustration zone.
        """
        if self.mode == "split":
            return np.array([3.2, 0.0, 0.0])
        return np.array([0.0, 0.0, 0.0])

    def reset_working_area(self):
        """
        Clears working area cursor when moving to a new section or board page.
        """
        self.current_left_y = 2.0
        self.left_step_count = 0

    @staticmethod
    def wrap_text(text: str, max_chars_per_line: int = 40) -> List[str]:
        words = text.split(" ")
        lines = []
        curr = []
        curr_len = 0
        for w in words:
            if curr_len + len(w) + 1 > max_chars_per_line:
                lines.append(" ".join(curr))
                curr = [w]
                curr_len = len(w)
            else:
                curr.append(w)
                curr_len += len(w) + 1
        if curr:
            lines.append(" ".join(curr))
        return lines
