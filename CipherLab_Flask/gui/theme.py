"""Colours and fonts of the cybersecurity dark theme."""
BG = "#060a16"
SIDEBAR = "#0a1022"
PANEL = "#0e1530"
CARD = "#111a38"
CARD_HOVER = "#17234c"
BORDER = "#1f2b55"
INPUT_BG = "#0a1128"

CYAN = "#22d3ee"
PURPLE = "#8b5cf6"
PURPLE_HOVER = "#7c3aed"
BLUE = "#3b82f6"
GREEN = "#22c55e"
GREEN_BG = "#0f2f22"
RED = "#ef4444"
RED_BG = "#3a1219"
AMBER = "#f59e0b"

TEXT = "#e6edf7"
MUTED = "#8b97b8"

FONT = "Segoe UI"
MONO = "Consolas"


def font(size=13, weight="normal"):
    return (FONT, size, weight)


def mono(size=13, weight="normal"):
    return (MONO, size, weight)
