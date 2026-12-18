"""Shared implementation of the Encrypt and Decrypt pages."""
import customtkinter as ctk

from gui import theme as T
from gui.components import (BasePage, Card, KeyField, OutputBox, StatusBanner, field_label,
                            primary_button, secondary_button, styled_menu, styled_textbox)
from services import cipher_service as svc
from utils.validation import CipherError


class OperationPage(BasePage):
    MODE = "encrypt"          # overridden by subclasses

    def __init__(self, master, app):
        enc = self.MODE == "encrypt"
        super().__init__(
            master, app,
            "Encrypt Message" if enc else "Decrypt Message",
            "Choose an algorithm, type your message and key, then press the button. "
            "The result is computed by your original algorithm files." if enc else
            "Choose the algorithm used to encrypt the message, enter the ciphertext and the key.",
            "🔒" if enc else "🔓")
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

        field_label(card, "PLAINTEXT (MESSAGE)" if enc else "CIPHERTEXT",
                    "The text to encrypt." if enc else "The encrypted text to decrypt."
                    ).grid(row=3, column=0, pady=(14, 4), **pad)
        self.text = styled_textbox(card, height=90)
        self.text.grid(row=4, column=0, **pad)

        field_label(card, "KEY", "The key format depends on the algorithm.").grid(
            row=5, column=0, pady=(14, 4), **pad)
        self.key = KeyField(card, allow_random=enc, text_getter=self._get_text)
        self.key.grid(row=6, column=0, **pad)

        btns = ctk.CTkFrame(card, fg_color="transparent")
        btns.grid(row=7, column=0, pady=(18, 8), **pad)
        primary_button(btns, "🔒  Encrypt" if enc else "🔓  Decrypt", self.run, width=170).grid(row=0, column=0)
        secondary_button(btns, "✖ Clear", self.clear, width=110).grid(row=0, column=1, padx=(10, 0))

        self.banner = StatusBanner(card)
        self.banner.grid(row=8, column=0, pady=(0, 16), **pad)

        self.output = OutputBox(self.content, "ENCRYPTED RESULT" if enc else "DECRYPTED RESULT", height=100)
        self.output.grid(row=1, column=0, sticky="ew", pady=(18, 0))

        self._on_algorithm(svc.algorithm_names()[0])

    # -------------------------------------------------------------- events
    def _get_text(self):
        return self.text.get("1.0", "end-1c")

    def _on_algorithm(self, name):
        self.alg_id = svc.name_to_id(name)
        info = svc.ALGORITHMS[self.alg_id]
        self.key.set_algorithm(self.alg_id)
        self.info.configure(text=f"{info.type}  •  {info.short}")
        self.banner.hide()

    def _enter(self, _e=None):
        self.run()
        return "break"

    def clear(self):
        self.text.delete("1.0", "end")
        self.key.clear()
        self.output.clear()
        self.banner.hide()

    def run(self):
        text = self._get_text().strip("\n")
        try:
            if self.MODE == "encrypt":
                res = svc.encrypt(self.alg_id, text, self.key.get())
            else:
                res = svc.decrypt(self.alg_id, text, self.key.get())
        except CipherError as exc:
            self.output.clear()
            self.banner.error(str(exc))
            return
        except Exception as exc:                      # never crash the GUI
            self.output.clear()
            self.banner.error(f"Unexpected error: {exc}")
            return

        self.output.set_text(res.text)
        msg = "Encryption successful!" if self.MODE == "encrypt" else "Decryption successful!"
        if self.alg_id == "otp" and self.MODE == "encrypt":
            self.key.set(res.key)                      # show the generated pad
            msg += f"  Pad used: {res.key}"
        if res.notes:
            msg += "\n" + "\n".join("• " + n for n in res.notes)
        self.banner.success(msg)
