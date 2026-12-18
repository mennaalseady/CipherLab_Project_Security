"""CipherLab - Encryption Learning & Practice Platform (entry point)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import customtkinter as ctk                      

from gui import theme as T                       
from gui.about_page import AboutPage             
from gui.algorithms_page import AlgorithmsPage   
from gui.dashboard import DashboardPage          
from gui.decryption_page import DecryptionPage   
from gui.encryption_page import EncryptionPage   
from gui.key_recovery_page import KeyRecoveryPage  
from gui.quiz_page import QuizPage               

NAV = [
    ("dashboard", "🏠", "Dashboard", DashboardPage),
    ("encrypt", "🔒", "Encrypt", EncryptionPage),
    ("decrypt", "🔓", "Decrypt", DecryptionPage),
    ("recovery", "🗝", "Key Recovery", KeyRecoveryPage),
    ("quiz", "🎓", "Student Practice", QuizPage),
    ("library", "📚", "Algorithms Library", AlgorithmsPage),
    ("about", "ℹ", "About Project", AboutPage),
]


class CipherLabApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        self.title("CipherLab – Encryption Learning & Practice Platform")
        self.geometry("1280x800")
        self.minsize(1000, 640)
        self.configure(fg_color=T.BG)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self.container = ctk.CTkFrame(self, fg_color=T.BG, corner_radius=0)
        self.container.grid(row=0, column=1, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        self.pages = {}
        for key, _icon, _label, cls in NAV:
            page = cls(self.container, self)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[key] = page
        self.current = None
        self.show_page("dashboard")

    def _build_sidebar(self):
        bar = ctk.CTkFrame(self, width=250, fg_color=T.SIDEBAR, corner_radius=0)
        bar.grid(row=0, column=0, sticky="nsw")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(bar, text="🛡 CipherLab", text_color=T.TEXT, font=T.font(24, "bold")).grid(
            row=0, column=0, pady=(28, 0), padx=20, sticky="w")
        ctk.CTkLabel(bar, text="ENCRYPTION LEARNING LAB", text_color=T.CYAN, font=T.font(10, "bold")).grid(
            row=1, column=0, padx=22, sticky="w", pady=(0, 24))
        self.nav_buttons = {}
        for i, (key, icon, label, _cls) in enumerate(NAV):
            btn = ctk.CTkButton(bar, text=f"  {icon}   {label}", anchor="w", height=44, corner_radius=10,
                                fg_color="transparent", hover_color=T.CARD_HOVER, text_color=T.MUTED,
                                font=T.font(14, "bold"), command=lambda k=key: self.show_page(k))
            btn.grid(row=2 + i, column=0, sticky="ew", padx=14, pady=3)
            self.nav_buttons[key] = btn
        bar.grid_rowconfigure(2 + len(NAV), weight=1)
        ctk.CTkLabel(bar, text="For educational use only\nInformation Security • v1.0",
                     text_color=T.MUTED, font=T.font(10), justify="left").grid(
            row=3 + len(NAV), column=0, padx=22, pady=20, sticky="sw")

    def show_page(self, key):
        if self.current == key:
            return
        if self.current:
            self.pages[self.current].on_hide()
        for k, btn in self.nav_buttons.items():
            active = k == key
            btn.configure(fg_color=T.PURPLE if active else "transparent",
                          text_color="white" if active else T.MUTED)
        self.pages[key].tkraise()
        self.pages[key].on_show()
        self.current = key


def main():
    CipherLabApp().mainloop()


if __name__ == "__main__":
    main()
