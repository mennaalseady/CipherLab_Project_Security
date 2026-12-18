import customtkinter as ctk

from gui import theme as T
from gui.components import (BasePage, Card, OutputBox, StatusBanner, field_label, primary_button,
                            secondary_button, styled_menu, styled_textbox)
from services import cipher_service as svc
from utils.validation import CipherError


class KeyRecoveryPage(BasePage):
    def __init__(self, master, app):
        super().__init__(
            master, app, "Key Recovery",
            "Known-plaintext attack: give the original message and its ciphertext and CipherLab "
            "tries to find the key, then checks it with the original encryption function.", "🗝")
        self.alg_id = svc.ALGORITHM_IDS[0]

        card = Card(self.content)
        card.grid(row=0, column=0, sticky="ew")
        card.grid_columnconfigure(0, weight=1)
        pad = dict(padx=20, sticky="ew")

        field_label(card, "ALGORITHM").grid(row=0, column=0, pady=(18, 4), **pad)
        self.menu = styled_menu(card, svc.algorithm_names(), command=self._on_algorithm)
        self.menu.grid(row=1, column=0, **pad)
        self.info = ctk.CTkLabel(card, text="", text_color=T.MUTED, font=T.font(12), anchor="w",
                                 justify="left", wraplength=760)
        self.info.grid(row=2, column=0, pady=(6, 0), **pad)

        field_label(card, "ORIGINAL PLAINTEXT").grid(row=3, column=0, pady=(14, 4), **pad)
        self.plain = styled_textbox(card, height=80)
        self.plain.grid(row=4, column=0, **pad)
        field_label(card, "CIPHERTEXT").grid(row=5, column=0, pady=(14, 4), **pad)
        self.cipher = styled_textbox(card, height=80)
        self.cipher.grid(row=6, column=0, **pad)

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=7, column=0, pady=(18, 8), **pad)
        primary_button(btns, "🗝  Recover Key", self.run, width=180).grid(row=0, column=0)
        secondary_button(btns, "✖ Clear", self.clear, width=110).grid(row=0, column=1, padx=(10, 0))

        self.banner = StatusBanner(card)
        self.banner.grid(row=8, column=0, pady=(0, 16), **pad)

        self.result = ctk.CTkFrame(self.content, fg_color="transparent")
        self.result.grid(row=1, column=0, sticky="ew", pady=(18, 0))
        self.result.grid_columnconfigure(0, weight=1)
        self.key_box = OutputBox(self.result, "RECOVERED KEY", height=60, copy_label="Key")
        self.key_box.grid(row=0, column=0, sticky="ew")
        self.details = ctk.CTkLabel(self.result, text="", text_color=T.TEXT, font=T.font(13),
                                    anchor="w", justify="left", wraplength=800)
        self.details.grid(row=1, column=0, sticky="w", pady=(12, 0), padx=4)
        self.key_box.grid_remove()
        self._on_algorithm(svc.algorithm_names()[0])

    def _on_algorithm(self, name):
        self.alg_id = svc.name_to_id(name)
        info = svc.ALGORITHMS[self.alg_id]
        self.info.configure(text=f"{info.type}  •  Key: {info.key_type}")
        self.banner.hide()

    def clear(self):
        self.plain.delete("1.0", "end")
        self.cipher.delete("1.0", "end")
        self.key_box.grid_remove()
        self.details.configure(text="")
        self.banner.hide()

    def run(self):
        self.key_box.grid_remove()
        self.details.configure(text="")
        plain = self.plain.get("1.0", "end-1c").strip("\n")
        cipher = self.cipher.get("1.0", "end-1c").strip("\n")
        if not plain.strip() or not cipher.strip():
            self.banner.error("Please enter both the original plaintext and the ciphertext.")
            return
        try:
            res = svc.recover_key(self.alg_id, plain, cipher)
        except CipherError as exc:
            self.banner.error(str(exc))
            return
        except Exception as exc:
            self.banner.error(f"Unexpected error: {exc}")
            return

        if res.status == "found":
            self.banner.success(res.message)
        elif res.status in ("multiple", "partial", "unsupported"):
            self.banner.info(res.message)
        else:
            self.banner.error(res.message)

        if res.has_key:
            title = "RECOVERED KEY" if res.status == "found" else (
                "KEY (NOT UNIQUE)" if res.status == "multiple" else "KNOWN PART OF THE KEY")
            self.key_box.title_label.configure(text=title)
            self.key_box.grid()
            self.key_box.set_text(res.key_text)
            self.key_box.box.configure(height=60 if res.status != "partial" else 110)
        if res.details:
            self.details.configure(text="\n\n".join("• " + d if "\n" not in d else d for d in res.details))
