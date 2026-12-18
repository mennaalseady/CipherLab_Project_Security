import customtkinter as ctk

from gui import theme as T
from gui.components import BasePage, Card
from services import cipher_service as svc


SHORT = {"caesar": "Caesar", "monoalphabetic": "Mono", "playfair": "Playfair",
         "rail_fence": "Rail Fence", "hill": "Hill", "otp": "OTP"}


class AlgorithmsPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "Algorithms Library",
                         "Browse the six supported ciphers. Every example below is computed live "
                         "by your original algorithm files.", "📚")
        self.filter = ctk.CTkSegmentedButton(
            self.content, values=["All"] + list(SHORT.values()),
            command=self._apply_filter, selected_color=T.PURPLE, selected_hover_color=T.PURPLE_HOVER,
            unselected_color=T.PANEL, unselected_hover_color=T.CARD_HOVER, fg_color=T.PANEL,
            text_color=T.TEXT, font=T.font(12, "bold"))
        self.filter.set("All")
        self.filter.grid(row=0, column=0, sticky="ew", pady=(0, 16))

        self.grid_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.grid_frame.grid(row=1, column=0, sticky="nsew")
        self.grid_frame.grid_columnconfigure((0, 1), weight=1, uniform="col")
        self.cards = {}
        for alg_id in svc.ALGORITHM_IDS:
            self.cards[alg_id] = self._build_card(alg_id)
        self._apply_filter("All")

    def _build_card(self, alg_id):
        info = svc.ALGORITHMS[alg_id]
        card = Card(self.grid_frame, hover=True)
        card.grid_columnconfigure(0, weight=1)
        r = 0

        def add(text, color=T.TEXT, size=13, weight="normal", fam=None, pady=(0, 2), bg=None):
            nonlocal r
            lbl = ctk.CTkLabel(card, text=text, text_color=color, anchor="w", justify="left",
                               wraplength=400, font=(fam or T.FONT, size, weight),
                               fg_color=bg or "transparent")
            lbl.grid(row=r, column=0, sticky="ew", padx=18, pady=pady)
            r += 1

        add(f"{info.icon}  {info.name}", T.TEXT, 18, "bold", pady=(16, 2))
        add(info.type.upper(), T.PURPLE, 11, "bold", pady=(0, 8))
        add(info.short, T.TEXT, 13, pady=(0, 8))
        add("HOW IT WORKS", T.CYAN, 11, "bold")
        add(info.how_it_works, T.MUTED, 12, pady=(0, 8))
        add("KEY TYPE", T.CYAN, 11, "bold")
        add(info.key_type, T.MUTED, 12, pady=(0, 8))
        try:
            plain, key, cipher, decrypted = svc.build_example(alg_id)
            ex_enc = f"Encrypt  {plain}  (key: {key})\n   →  {cipher}"
            ex_dec = f"Decrypt  {cipher}  (key: {key})\n   →  {decrypted}"
        except Exception as exc:
            ex_enc = ex_dec = f"Example unavailable: {exc}"
        add("EXAMPLE OF ENCRYPTION", T.CYAN, 11, "bold")
        add(ex_enc, T.GREEN, 12, fam=T.MONO, pady=(0, 8))
        add("EXAMPLE OF DECRYPTION", T.CYAN, 11, "bold")
        add(ex_dec, T.GREEN, 12, fam=T.MONO, pady=(0, 16))
        card.enable_hover()
        return card

    def _apply_filter(self, value):
        for card in self.cards.values():
            card.grid_forget()
        shown = [a for a in svc.ALGORITHM_IDS if value == "All" or SHORT[a] == value]
        cols = 2 if len(shown) > 1 else 1
        for i, alg_id in enumerate(shown):
            self.cards[alg_id].grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8,
                                    columnspan=1 if cols == 2 else 2)
