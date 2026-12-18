import random

import customtkinter as ctk

from gui import theme as T
from gui.components import BasePage, Card, primary_button, secondary_button
from services import cipher_service as svc


class DashboardPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "", "", "")
        # replace the generic header with a hero banner
        hero = Card(self.content, fg_color=T.PANEL, border_color=T.PURPLE, corner_radius=18)
        hero.grid(row=0, column=0, sticky="ew")
        hero.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(hero, text="🛡  CipherLab", text_color=T.TEXT, font=T.font(36, "bold"),
                     anchor="w").grid(row=0, column=0, sticky="w", padx=28, pady=(24, 0))
        ctk.CTkLabel(hero, text="Encryption Learning & Practice Platform", text_color=T.CYAN,
                     font=T.font(16, "bold"), anchor="w").grid(row=1, column=0, sticky="w", padx=28)
        ctk.CTkLabel(
            hero, text="Welcome, cyber-student! Encrypt and decrypt messages, recover keys from known "
                       "plaintext, explore how each algorithm works and test yourself in the practice quiz. "
                       "All results are computed by your own algorithm implementations.",
            text_color=T.MUTED, font=T.font(13), anchor="w", justify="left", wraplength=860
        ).grid(row=2, column=0, sticky="w", padx=28, pady=(8, 10))
        self.stream = ctk.CTkLabel(hero, text="", text_color=T.PURPLE, font=T.mono(12), anchor="w")
        self.stream.grid(row=3, column=0, sticky="ew", padx=28, pady=(0, 20))
        self._anim = None

        # quick access
        ctk.CTkLabel(self.content, text="QUICK ACCESS", text_color=T.CYAN, font=T.font(12, "bold"),
                     anchor="w").grid(row=1, column=0, sticky="w", pady=(22, 8))
        quick = ctk.CTkFrame(self.content, fg_color="transparent")
        quick.grid(row=2, column=0, sticky="ew")
        items = [("🔒  Encryption", "encrypt"), ("🔓  Decryption", "decrypt"),
                 ("🗝  Key Recovery", "recovery"), ("🎓  Student Practice", "quiz"),
                 ("📚  Algorithms Info", "library")]
        for i, (label, page) in enumerate(items):
            quick.grid_columnconfigure(i, weight=1, uniform="q")
            btn = (primary_button if i == 3 else secondary_button)(
                quick, label, lambda p=page: self.app.show_page(p), height=48)
            btn.grid(row=0, column=i, sticky="ew", padx=4)

        # algorithm cards
        ctk.CTkLabel(self.content, text="AVAILABLE ALGORITHMS", text_color=T.CYAN,
                     font=T.font(12, "bold"), anchor="w").grid(row=3, column=0, sticky="w", pady=(26, 8))
        grid = ctk.CTkFrame(self.content, fg_color="transparent")
        grid.grid(row=4, column=0, sticky="ew")
        grid.grid_columnconfigure((0, 1, 2), weight=1, uniform="a")
        for i, a in enumerate(svc.ALGORITHMS.values()):
            card = Card(grid, hover=True)
            card.grid(row=i // 3, column=i % 3, sticky="nsew", padx=6, pady=6)
            ctk.CTkLabel(card, text=a.icon, font=(T.FONT, 30)).pack(anchor="w", padx=18, pady=(16, 0))
            ctk.CTkLabel(card, text=a.name, text_color=T.TEXT, font=T.font(15, "bold"), anchor="w",
                         wraplength=230, justify="left").pack(anchor="w", padx=18, pady=(4, 0))
            ctk.CTkLabel(card, text=a.type, text_color=T.PURPLE, font=T.font(11, "bold"), anchor="w",
                         wraplength=230, justify="left").pack(anchor="w", padx=18)
            ctk.CTkLabel(card, text=a.short, text_color=T.MUTED, font=T.font(12), anchor="w",
                         wraplength=230, justify="left").pack(anchor="w", padx=18, pady=(6, 16))
            card.enable_hover()
            for w in [card] + card.winfo_children():
                try:
                    w.bind("<Button-1>", lambda e: self.app.show_page("library"), add=True)
                except (TypeError, ValueError):
                    pass

    # small "data stream" animation only while the dashboard is visible
    def _tick(self):
        bits = "".join(random.choice("0123456789ABCDEF") for _ in range(64))
        self.stream.configure(text="» " + " ".join(bits[i:i + 4] for i in range(0, 64, 4)))
        self._anim = self.after(220, self._tick)

    def on_show(self):
        if self._anim is None:
            self._tick()

    def on_hide(self):
        if self._anim is not None:
            self.after_cancel(self._anim)
            self._anim = None
