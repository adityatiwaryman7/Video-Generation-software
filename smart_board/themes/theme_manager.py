"""
Theme Manager for Aagron Smart Board AI Teacher
Supports Whiteboard and Blackboard themes with distinct typography, palettes, and styles.
"""

from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class BoardTheme:
    name: str
    bg_color: str
    text_color: str
    secondary_text: str
    accent_color: str
    highlight_color: str
    box_color: str
    grid_color: str
    math_font: str
    text_font: str
    hindi_font: str

WHITEBOARD_THEME = BoardTheme(
    name="whiteboard",
    bg_color="#F8F9FA",
    text_color="#1A202C",       # Dark blue-black marker ink
    secondary_text="#4A5568",   # Slate marker
    accent_color="#2B6CB0",     # Blue marker
    highlight_color="#DD6B20",  # Orange marker highlight
    box_color="#C53030",        # Red marker box
    grid_color="#E2E8F0",       # Faint guide lines
    math_font="Cambria Math",
    text_font="Segoe UI",
    hindi_font="Nirmala UI"
)

BLACKBOARD_THEME = BoardTheme(
    name="blackboard",
    bg_color="#1B2A20",         # Deep slate green chalkboard
    text_color="#F7FAFC",       # White chalk
    secondary_text="#CBD5E0",   # Soft white chalk
    accent_color="#ECC94B",     # Yellow chalk
    highlight_color="#63B3ED",  # Light blue chalk
    box_color="#F6AD55",        # Orange-peach chalk box
    grid_color="#2D3748",       # Faint grid lines
    math_font="Cambria Math",
    text_font="Segoe Print",    # Natural chalkboard handwriting font
    hindi_font="Nirmala UI"
)

def get_theme(theme_name: str) -> BoardTheme:
    if theme_name.lower() in ["blackboard", "chalkboard", "dark"]:
        return BLACKBOARD_THEME
    return WHITEBOARD_THEME
