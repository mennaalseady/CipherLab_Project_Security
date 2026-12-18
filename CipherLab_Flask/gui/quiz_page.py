import customtkinter as ctk

from gui import theme as T
from gui.components import (BasePage, Card, StatTile, StatusBanner, field_label, primary_button,
                            secondary_button, styled_entry)
from quiz.question_generator import DIFFICULTIES, LEVELS
from quiz.quiz_manager import QuizSession
from quiz.scoring import ScoreTracker


class QuizPage(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app, "Student Practice",
                         "Solve randomly generated encryption exercises. Answers are checked automatically "
                         "with your original algorithm functions.", "🎓")
        self.session = None
        self._timer_job = None
        self._remaining = 0
        self._running = False
        self.content.grid_rowconfigure(0, weight=1)

        self._build_setup()
        self._build_run()
        self._build_results()
        self._show("setup")

    # ------------------------------------------------------------- views
    def _show(self, name):
        self._view = name
        for key, frame in (("setup", self.setup), ("run", self.run), ("results", self.results)):
            if key == name:
                frame.grid(row=0, column=0, sticky="nsew")
            else:
                frame.grid_forget()

    # ------------------------------------------------------------- setup
    def _build_setup(self):
        self.setup = Card(self.content)
        self.setup.grid_columnconfigure(0, weight=1)
        pad = dict(padx=24, sticky="ew")
        ctk.CTkLabel(self.setup, text="Start a new quiz", text_color=T.TEXT, font=T.font(20, "bold"),
                     anchor="w").grid(row=0, column=0, pady=(20, 4), **pad)
        field_label(self.setup, "DIFFICULTY").grid(row=1, column=0, pady=(12, 4), **pad)
        self.diff = self._segmented(self.setup, list(DIFFICULTIES), self._on_difficulty)
        self.diff.set("Easy")
        self.diff.grid(row=2, column=0, **pad)
        self.diff_info = ctk.CTkLabel(self.setup, text="", text_color=T.MUTED, font=T.font(12),
                                      anchor="w", justify="left", wraplength=780)
        self.diff_info.grid(row=3, column=0, pady=(6, 0), **pad)
        field_label(self.setup, "NUMBER OF QUESTIONS").grid(row=4, column=0, pady=(16, 4), **pad)
        self.count = self._segmented(self.setup, ["5", "10", "15"], None)
        self.count.set("5")
        self.count.grid(row=5, column=0, **pad)
        self.timer_var = ctk.BooleanVar(value=False)
        ctk.CTkSwitch(self.setup, text="Enable countdown timer (per question)", variable=self.timer_var,
                      progress_color=T.PURPLE, text_color=T.TEXT, font=T.font(13)).grid(
            row=6, column=0, pady=(18, 0), **pad)
        primary_button(self.setup, "▶  Start Quiz", self.start, width=200, height=46).grid(
            row=7, column=0, pady=(24, 24), padx=24, sticky="w")
        self._on_difficulty("Easy")

    @staticmethod
    def _segmented(master, values, command):
        return ctk.CTkSegmentedButton(master, values=values, command=command, selected_color=T.PURPLE,
                                      selected_hover_color=T.PURPLE_HOVER, unselected_color=T.PANEL,
                                      unselected_hover_color=T.CARD_HOVER, fg_color=T.PANEL,
                                      text_color=T.TEXT, font=T.font(13, "bold"), height=38)

    def _on_difficulty(self, value):
        lvl = LEVELS[value]
        self.diff_info.configure(text=f"{lvl['description']}  (Timer: {lvl['seconds']} s per question)")

    # --------------------------------------------------------------- run
    def _build_run(self):
        self.run = ctk.CTkFrame(self.content, fg_color="transparent")
        self.run.grid_columnconfigure(0, weight=1)

        tiles = ctk.CTkFrame(self.run, fg_color="transparent")
        tiles.grid(row=0, column=0, sticky="ew")
        self.tiles = {}
        for i, (key, title, color) in enumerate([("q", "QUESTION", T.TEXT), ("score", "SCORE", T.CYAN),
                                                 ("ok", "CORRECT", T.GREEN), ("bad", "INCORRECT", T.RED),
                                                 ("timer", "TIME LEFT", T.AMBER)]):
            tiles.grid_columnconfigure(i, weight=1, uniform="t")
            tile = StatTile(tiles, title, "0", color)
            tile.grid(row=0, column=i, sticky="ew", padx=4)
            self.tiles[key] = tile

        self.progress = ctk.CTkProgressBar(self.run, progress_color=T.PURPLE, fg_color=T.PANEL, height=10)
        self.progress.grid(row=1, column=0, sticky="ew", padx=4, pady=(14, 14))
        self.progress.set(0)

        q = Card(self.run, fg_color=T.PANEL, border_color=T.PURPLE)
        q.grid(row=2, column=0, sticky="ew")
        q.grid_columnconfigure(1, weight=1)
        self.q_labels = {}
        for r, (key, title) in enumerate([("alg", "Algorithm"), ("plain", "Plaintext"),
                                          ("key", "Key"), ("task", "Task")]):
            ctk.CTkLabel(q, text=title + ":", text_color=T.MUTED, font=T.font(14, "bold"),
                         anchor="nw").grid(row=r, column=0, sticky="nw", padx=(22, 12),
                                           pady=(18 if r == 0 else 6, 0))
            lbl = ctk.CTkLabel(q, text="", text_color=T.TEXT, font=T.mono(18, "bold") if key != "task" else T.font(14),
                               anchor="w", justify="left", wraplength=640)
            lbl.grid(row=r, column=1, sticky="w", pady=(18 if r == 0 else 6, 0))
            self.q_labels[key] = lbl
        self.q_labels["alg"].configure(text_color=T.CYAN, font=T.font(18, "bold"))
        self.rule = ctk.CTkLabel(q, text="", text_color=T.MUTED, font=T.font(12), anchor="w",
                                 justify="left", wraplength=780)
        self.rule.grid(row=4, column=0, columnspan=2, sticky="w", padx=22, pady=(10, 18))

        ans = Card(self.run)
        ans.grid(row=3, column=0, sticky="ew", pady=(14, 0))
        ans.grid_columnconfigure(0, weight=1)
        field_label(ans, "YOUR ANSWER (CIPHERTEXT)").grid(row=0, column=0, sticky="w", padx=20, pady=(16, 4))
        self.answer = styled_entry(ans, "Type the encrypted text here")
        self.answer.grid(row=1, column=0, sticky="ew", padx=20)
        self.answer.bind("<Return>", self._enter)
        row = ctk.CTkFrame(ans, fg_color="transparent")
        row.grid(row=2, column=0, sticky="w", padx=20, pady=(14, 6))
        self.submit_btn = primary_button(row, "✔  Submit Answer", self.submit, width=170)
        self.submit_btn.grid(row=0, column=0)
        self.next_btn = secondary_button(row, "Next Question  ➜", self.next_question, width=170)
        self.next_btn.grid(row=0, column=1, padx=10)
        secondary_button(row, "↻ Restart Quiz", self.start, width=140).grid(row=0, column=2)
        self.feedback = StatusBanner(ans)
        self.feedback.grid(row=3, column=0, sticky="ew", padx=20, pady=(8, 16))
        self.feedback.hide()

    # ----------------------------------------------------------- results
    def _build_results(self):
        self.results = Card(self.content, fg_color=T.PANEL, border_color=T.PURPLE)
        self.results.grid_columnconfigure(0, weight=1)
        ctk.CTkLabel(self.results, text="QUIZ COMPLETE", text_color=T.CYAN, font=T.font(14, "bold")).grid(
            row=0, column=0, pady=(26, 0))
        self.pct = ctk.CTkLabel(self.results, text="0%", text_color=T.TEXT, font=T.font(64, "bold"))
        self.pct.grid(row=1, column=0)
        self.res_text = ctk.CTkLabel(self.results, text="", text_color=T.TEXT, font=T.font(15),
                                     justify="center")
        self.res_text.grid(row=2, column=0, pady=(0, 6))
        self.res_feedback = ctk.CTkLabel(self.results, text="", text_color=T.MUTED, font=T.font(14),
                                         wraplength=700, justify="center")
        self.res_feedback.grid(row=3, column=0, pady=(6, 14))
        self.review = ctk.CTkLabel(self.results, text="", text_color=T.MUTED, font=T.mono(12),
                                   justify="left", anchor="w")
        self.review.grid(row=4, column=0, padx=30, sticky="w")
        row = ctk.CTkFrame(self.results, fg_color="transparent")
        row.grid(row=5, column=0, pady=(16, 26))
        primary_button(row, "↻  Play Again", self.start, width=160).grid(row=0, column=0)
        secondary_button(row, "⚙ Change Settings", lambda: self._show("setup"), width=170).grid(
            row=0, column=1, padx=10)

    # -------------------------------------------------------------- flow
    def start(self):
        self._cancel_timer()
        self.session = QuizSession(self.diff.get(), int(self.count.get()), self.timer_var.get())
        self._update_tiles()
        self.progress.set(0)
        self._show("run")
        self._load_question()

    def _load_question(self):
        s = self.session
        q = s.next_question()
        self.q_labels["alg"].configure(text=q.algorithm.name)
        self.q_labels["plain"].configure(text=q.plaintext)
        self.q_labels["key"].configure(text=q.key_display)
        self.q_labels["task"].configure(text="Encrypt the given plaintext using the specified algorithm and key.")
        self.rule.configure(text=f"Key = {q.algorithm.key_label}.  Rule: {q.algorithm.quiz_hint}")
        self.answer.configure(state="normal")
        self.answer.delete(0, "end")
        self.answer.focus_set()
        self.submit_btn.configure(state="normal")
        self.next_btn.configure(state="disabled")
        self.feedback.hide()
        self._update_tiles()
        self._running = True
        if s.timer_enabled:
            self._remaining = s.seconds_per_question
            self._tick()
        else:
            self.tiles["timer"].set("—", T.MUTED)

    def _enter(self, _e=None):
        if self.session and self.session.answered_current:
            self.next_question()
        else:
            self.submit()

    def submit(self, timed_out=False):
        s = self.session
        if not s or s.answered_current:
            return
        given = self.answer.get()
        if not timed_out and not given.strip():
            self.feedback.error("Please type your answer before submitting.")
            return
        self._cancel_timer()
        self._running = False
        result = s.submit(given)
        self.answer.configure(state="disabled")
        self.submit_btn.configure(state="disabled")
        last = s.finished
        self.next_btn.configure(state="normal", text="See Results  ➜" if last else "Next Question  ➜")
        if result.is_correct:
            self.feedback.success("Correct Answer!  +1 point")
        else:
            prefix = "Time is up!  " if timed_out and not given.strip() else ""
            self.feedback.error(f"{prefix}Incorrect Answer.   Correct ciphertext:  {result.expected}")
        self._update_tiles()
        self.progress.set(s.tracker.answered / s.total_questions)
        self.next_btn.focus_set()

    def next_question(self):
        s = self.session
        if not s or not s.answered_current:
            return
        if s.finished:
            self._show_results()
        else:
            self._load_question()

    def _show_results(self):
        t = self.session.tracker
        pct = t.percentage
        color = T.GREEN if pct >= 60 else (T.AMBER if pct >= 40 else T.RED)
        self.pct.configure(text=f"{pct}%", text_color=color)
        self.res_text.configure(
            text=f"Score: {t.score} / {t.total_questions}     Correct: {t.correct}     Incorrect: {t.incorrect}"
                 f"     Difficulty: {self.session.difficulty}")
        self.res_feedback.configure(text=ScoreTracker.feedback(pct))
        lines = []
        for i, (q, given, expected, ok) in enumerate(self.session.history, 1):
            mark = "✔" if ok else "✖"
            lines.append(f"{mark} {i:>2}. {q.algorithm.name[:22]:<22} {q.plaintext:<10} → {expected}"
                         + ("" if ok else f"   (you: {given.strip() or '—'})"))
        self.review.configure(text="\n".join(lines))
        self._show("results")

    def _update_tiles(self):
        s = self.session
        if not s:
            return
        t = s.tracker
        self.tiles["q"].set(f"{min(s.question_number, s.total_questions)}/{s.total_questions}")
        self.tiles["score"].set(t.score)
        self.tiles["ok"].set(t.correct)
        self.tiles["bad"].set(t.incorrect)

    # ------------------------------------------------------------- timer
    def _tick(self):
        self.tiles["timer"].set(f"{self._remaining}s", T.RED if self._remaining <= 10 else T.AMBER)
        if self._remaining <= 0:
            self._timer_job = None
            self.submit(timed_out=True)
            return
        self._remaining -= 1
        self._timer_job = self.after(1000, self._tick)

    def _cancel_timer(self):
        if self._timer_job is not None:
            self.after_cancel(self._timer_job)
            self._timer_job = None

    def on_hide(self):          # pause while the student looks at other pages
        self._cancel_timer()

    def on_show(self):
        s = self.session
        if self._view == "run" and s and s.timer_enabled and self._running and self._timer_job is None:
            self._tick()
