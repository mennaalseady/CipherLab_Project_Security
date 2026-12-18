import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALGORITHMS_DIR = os.path.join(ROOT_DIR, "algorithms")
ICONS_DIR = os.path.join(ROOT_DIR, "assets", "icons")


def format_matrix(m):
    """Square matrix -> multi-line text."""
    return "\n".join("[ " + "  ".join(f"{v:>2}" for v in row) + " ]" for row in m)


def matrix_to_key_string(m):
    return " ".join(str(v) for row in m for v in row)


def copy_to_clipboard(widget, text):
    widget.clipboard_clear()
    widget.clipboard_append(text)
    widget.update()
