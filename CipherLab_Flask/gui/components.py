"""Reusable GUI building blocks."""
import tkinter as tk

import customtkinter as ctk

from gui import theme as T
from quiz.question_generator import generate_key
from services import cipher_service as svc
from utils.helpers import ALGORITHMS_DIR, copy_to_clipboard
import os


# ------------------------------------------------------------------ tooltip
class Tooltip:
    def __init__(self, widget, text):
        self.widget, self.text, self.tip = widget, text, None
        widget.bind("<Enter>", self._show, add=True)
        widget.bind("<Leave>", self._hide, add=True)

    def _show(self, _event=None):
        if self.tip or not self.text:
            return
        x = self.widget.winfo_rootx() + 12
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self.tip = tk.Toplevel(self.widget)
        self.tip.wm_overrideredirect(True)
        self.tip.wm_geometry(f"+{x}+{y}")
        tk.Label(self.tip, text=self.text, bg=T.PANEL, fg=T.TEXT, relief="solid", borderwidth=1,
                 font=(T.FONT, 10), justify="left", wraplength=320, padx=8, pady=5).pack()

    def _hide(self, _event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


# --------------------------------------------------------------------- card
class Card(ctk.CTkFrame):
    def __init__(self, master, hover=False, **kw):
        kw.setdefault("fg_color", T.CARD)
        kw.setdefault("corner_radius", 14)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", T.BORDER)
        super().__init__(master, **kw)
        self._hover_enabled = hover

    def enable_hover(self):
        """Call after all children were created."""
        if self._hover_enabled:
            self._bind_tree(self)

    def _bind_tree(self, widget):
        try:
            widget.bind("<Enter>", self._hl_on, add=True)
            widget.bind("<Leave>", self._hl_off, add=True)
        except (TypeError, ValueError):
            pass
        for child in widget.winfo_children():
            self._bind_tree(child)

    def _hl_on(self, _e=None):
        self.configure(border_color=T.CYAN, fg_color=T.CARD_HOVER)

    def _hl_off(self, _e=None):
        x, y = self.winfo_pointerxy()
        w = self.winfo_containing(x, y)
        if w is not None and str(w).startswith(str(self)):
            return
        self.configure(border_color=T.BORDER, fg_color=T.CARD)


# ------------------------------------------------------------------ buttons
def primary_button(master, text, command, **kw):
    kw.setdefault("height", 40)
    kw.setdefault("corner_radius", 10)
    kw.setdefault("font", T.font(14, "bold"))
    return ctk.CTkButton(master, text=text, command=command, fg_color=T.PURPLE,
                         hover_color=T.PURPLE_HOVER, text_color="white", **kw)


def secondary_button(master, text, command, **kw):
    kw.setdefault("height", 40)
    kw.setdefault("corner_radius", 10)
    kw.setdefault("font", T.font(13, "bold"))
    return ctk.CTkButton(master, text=text, command=command, fg_color="transparent",
                         border_width=1, border_color=T.CYAN, text_color=T.CYAN,
                         hover_color=T.CARD_HOVER, **kw)


def styled_entry(master, placeholder="", **kw):
    kw.setdefault("height", 40)
    return ctk.CTkEntry(master, placeholder_text=placeholder, fg_color=T.INPUT_BG,
                        border_color=T.BORDER, text_color=T.TEXT, corner_radius=10,
                        font=T.mono(14), **kw)


def styled_textbox(master, height=90, **kw):
    return ctk.CTkTextbox(master, height=height, fg_color=T.INPUT_BG, border_width=1,
                          border_color=T.BORDER, text_color=T.TEXT, corner_radius=10,
                          font=T.mono(14), wrap="word", **kw)


def styled_menu(master, values, command=None, **kw):
    return ctk.CTkOptionMenu(master, values=values, command=command, fg_color=T.INPUT_BG,
                             button_color=T.PURPLE, button_hover_color=T.PURPLE_HOVER,
                             dropdown_fg_color=T.PANEL, dropdown_hover_color=T.CARD_HOVER,
                             dropdown_text_color=T.TEXT, text_color=T.TEXT, height=40,
                             corner_radius=10, font=T.font(14), dropdown_font=T.font(13), **kw)


def field_label(master, text, tip=None):
    lbl = ctk.CTkLabel(master, text=text, text_color=T.CYAN, font=T.font(12, "bold"), anchor="w")
    if tip:
        Tooltip(lbl, tip)
    return lbl


# ------------------------------------------------------------ status banner
class StatusBanner(ctk.CTkLabel):
    """Coloured message bar (success / error / info)."""

    def __init__(self, master, **kw):
        super().__init__(master, text="", anchor="w", justify="left", corner_radius=10,
                         font=T.font(13, "bold"), wraplength=760, **kw)
        self._hidden = False

    def _show(self, text, fg, bg):
        text = "  " + text.replace("\n", "\n    ") + "  "
        self.configure(text=text, text_color=fg, fg_color=bg)
        if self._hidden:
            self.grid()
            self._hidden = False

    def success(self, text):
        self._show("✔  " + text, T.GREEN, T.GREEN_BG)

    def error(self, text):
        self._show("✖  " + text, T.RED, T.RED_BG)

    def info(self, text):
        self._show("ℹ  " + text, T.CYAN, T.PANEL)

    def hide(self):
        """Collapse the banner. Call after the banner has been placed with grid()."""
        self.configure(text="")
        self.grid_remove()
        self._hidden = True


# --------------------------------------------------------------- output box
class OutputBox(Card):
    """Read-only, visually distinct result area with a Copy button."""

    def __init__(self, master, title="Result", height=90, copy_label="Result", **kw):
        super().__init__(master, fg_color=T.PANEL, border_color=T.PURPLE, **kw)
        self.grid_columnconfigure(0, weight=1)
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 4))
        head.grid_columnconfigure(0, weight=1)
        self.title_label = ctk.CTkLabel(head, text=title, text_color=T.PURPLE,
                                        font=T.font(12, "bold"), anchor="w")
        self.title_label.grid(row=0, column=0, sticky="w")
        self._copy_text = f"📋 Copy {copy_label}"
        self.copy_btn = ctk.CTkButton(head, text=self._copy_text, width=130, height=30,
                                      fg_color=T.PURPLE, hover_color=T.PURPLE_HOVER,
                                      font=T.font(12, "bold"), command=self.copy)
        self.copy_btn.grid(row=0, column=1, sticky="e")
        self.box = ctk.CTkTextbox(self, height=height, fg_color="#0b0f26", border_width=0,
                                  text_color=T.CYAN, font=T.mono(16, "bold"), wrap="word")
        self.box.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 14))
        self.box.configure(state="disabled")

    def set_text(self, text):
        self.box.configure(state="normal")
        self.box.delete("1.0", "end")
        self.box.insert("1.0", text)
        self.box.configure(state="disabled")

    def get_text(self):
        return self.box.get("1.0", "end-1c")

    def clear(self):
        self.set_text("")

    def copy(self):
        text = self.get_text()
        if not text.strip():
            return
        copy_to_clipboard(self, text)
        self.copy_btn.configure(text="✔ Copied!")
        self.after(1400, lambda: self.copy_btn.configure(text=self._copy_text))


# ---------------------------------------------------------------- key field
class KeyField(ctk.CTkFrame):
    """Key entry whose hint/placeholder follows the selected algorithm."""

    def __init__(self, master, allow_random=True, text_getter=None):
        super().__init__(master, fg_color="transparent")
        self.alg_id = "caesar"
        self.text_getter = text_getter
        self.grid_columnconfigure(0, weight=1)
        self.entry = styled_entry(self)
        self.entry.grid(row=0, column=0, sticky="ew")
        col = 1
        self.random_btn = None
        if allow_random:
            self.random_btn = secondary_button(self, "🎲 Random", self._random, width=110)
            self.random_btn.grid(row=0, column=col, padx=(8, 0))
            Tooltip(self.random_btn, "Generate a valid random key for the selected algorithm.")
            col += 1
        self.file_btn = secondary_button(self, "📂 hill_key.txt", self._load_file, width=130)
        self.file_btn.grid(row=0, column=col, padx=(8, 0))
        Tooltip(self.file_btn, "Load the 2x2 key stored in algorithms/hill_key.txt")
        self.hint = ctk.CTkLabel(self, text="", text_color=T.MUTED, font=T.font(11),
                                 anchor="w", justify="left", wraplength=700)
        self.hint.grid(row=1, column=0, columnspan=4, sticky="w", pady=(4, 0))
        self.set_algorithm("caesar")

    def set_algorithm(self, alg_id):
        self.alg_id = alg_id
        info = svc.ALGORITHMS[alg_id]
        self.entry.configure(placeholder_text=info.key_hint)
        self.hint.configure(text=f"{info.key_label}: {info.key_type}")
        if alg_id == "hill":
            self.file_btn.grid()
        else:
            self.file_btn.grid_remove()

    def get(self):
        return self.entry.get()

    def set(self, value):
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def clear(self):
        self.entry.delete(0, "end")

    def _random(self):
        text = self.text_getter() if self.text_getter else ""
        self.set(generate_key(self.alg_id, text, "Medium"))

    def _load_file(self):
        path = os.path.join(ALGORITHMS_DIR, "hill_key.txt")
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.set(f.read().strip())
        except OSError as exc:
            self.hint.configure(text=f"Could not read hill_key.txt: {exc}", text_color=T.RED)


# ----------------------------------------------------------------- stat tile
class StatTile(Card):
    def __init__(self, master, title, value="0", color=T.CYAN):
        super().__init__(master, corner_radius=12)
        self.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self, text=title, text_color=T.MUTED, font=T.font(11, "bold")).grid(
            row=0, column=0, pady=(10, 0))
        self.value = ctk.CTkLabel(self, text=value, text_color=color, font=T.font(24, "bold"))
        self.value.grid(row=1, column=0, pady=(0, 10))

    def set(self, value, color=None):
        self.value.configure(text=str(value))
        if color:
            self.value.configure(text_color=color)


# ----------------------------------------------------------------- base page
class BasePage(ctk.CTkFrame):
    """Scrollable page with a title header. Content goes into ``self.content``."""

    def __init__(self, master, app, title, subtitle="", icon=""):
        super().__init__(master, fg_color=T.BG, corner_radius=0)
        self.app = app
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.scroll = ctk.CTkScrollableFrame(self, fg_color=T.BG, corner_radius=0,
                                             scrollbar_button_color=T.BORDER,
                                             scrollbar_button_hover_color=T.PURPLE)
        self.scroll.grid(row=0, column=0, sticky="nsew")
        self.scroll.grid_columnconfigure(0, weight=1)

        head = ctk.CTkFrame(self.scroll, fg_color="transparent")
        head.grid(row=0, column=0, sticky="ew", padx=30, pady=(26 if title else 12, 14 if title else 0))
        if title:
            ctk.CTkLabel(head, text=f"{icon}  {title}".strip(), text_color=T.TEXT,
                         font=T.font(28, "bold"), anchor="w").grid(row=0, column=0, sticky="w")
            if subtitle:
                ctk.CTkLabel(head, text=subtitle, text_color=T.MUTED, font=T.font(13), anchor="w",
                             justify="left", wraplength=820).grid(row=1, column=0, sticky="w", pady=(2, 0))
            ctk.CTkFrame(head, height=3, width=90, fg_color=T.CYAN, corner_radius=2).grid(
                row=2, column=0, sticky="w", pady=(10, 0))

        self.content = ctk.CTkFrame(self.scroll, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 30))
        self.content.grid_columnconfigure(0, weight=1)

    def on_show(self):
        pass

    def on_hide(self):
        pass
