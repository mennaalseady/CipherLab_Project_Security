import customtkinter as ctk

from gui import theme as T
from gui.components import BasePage, Card
from services import cipher_service as svc


class AboutPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "About Project", "CipherLab – Encryption Learning & Practice Platform", "ℹ")
        sections = [
            ("PROJECT", "CipherLab is a desktop application for learning and practising classical and "
                        "modern-style encryption algorithms. It wraps a set of Python implementations "
                        "written for the course and lets students use them through a friendly interface."),
            ("PURPOSE", "To help students understand how each algorithm transforms a message, how keys "
                        "behave, and when a key can (or cannot) be recovered - and to practise through an "
                        "interactive quiz with automatic correction."),
            ("COURSE CONTEXT", "Information Security. Topics covered: substitution and transposition "
                               "ciphers, polygraphic ciphers, linear algebra in cryptography (Hill), and "
                               "perfect secrecy (One-Time Pad)."),
            ("HOW IT WORKS", "All encryption, decryption and key-recovery results come directly from the "
                             "original algorithm files stored in the 'algorithms' folder, which are never "
                             "modified. The GUI only validates input and displays the results."),
            ("EDUCATIONAL USE", "This tool is designed for learning. These classical ciphers are NOT secure "
                                "for protecting real data - use modern, standard cryptography (AES, RSA, TLS) "
                                "in real systems."),
        ]
        for i, (title, body) in enumerate(sections):
            card = Card(self.content)
            card.grid(row=i, column=0, sticky="ew", pady=6)
            ctk.CTkLabel(card, text=title, text_color=T.CYAN, font=T.font(12, "bold"), anchor="w").pack(
                anchor="w", padx=20, pady=(14, 2))
            ctk.CTkLabel(card, text=body, text_color=T.TEXT, font=T.font(13), anchor="w", justify="left",
                         wraplength=800).pack(anchor="w", padx=20, pady=(0, 14))

        card = Card(self.content)
        card.grid(row=len(sections), column=0, sticky="ew", pady=6)
        ctk.CTkLabel(card, text="SUPPORTED ALGORITHMS", text_color=T.CYAN, font=T.font(12, "bold")).pack(
            anchor="w", padx=20, pady=(14, 6))
        for a in svc.ALGORITHMS.values():
            ctk.CTkLabel(card, text=f"{a.icon}  {a.name}  —  {a.type}", text_color=T.TEXT,
                         font=T.font(13), anchor="w").pack(anchor="w", padx=28, pady=1)
        ctk.CTkLabel(card, text="").pack(pady=4)
