"""Runs a quiz session: question flow, answer checking and scoring."""
from dataclasses import dataclass

from quiz.question_generator import LEVELS, generate_question
from quiz.scoring import ScoreTracker
from services import cipher_service as svc


@dataclass
class AnswerResult:
    is_correct: bool
    expected: str
    given: str


def normalize_answer(text):
    """Case and spaces are ignored when comparing: the quiz words contain no spaces
    and the cipher outputs are uppercase letters."""
    return "".join(str(text).split()).upper()


def compute_correct_answer(question):
    """Ask the ORIGINAL encryption function for the right ciphertext."""
    return svc.encrypt(question.alg_id, question.plaintext, question.key).text


class QuizSession:
    def __init__(self, difficulty="Easy", total_questions=10, timer_enabled=False):
        self.difficulty = difficulty
        self.total_questions = total_questions
        self.timer_enabled = timer_enabled
        self.tracker = ScoreTracker(total_questions)
        self.question = None
        self.question_number = 0
        self.answered_current = False
        self.history = []

    @property
    def seconds_per_question(self):
        return LEVELS[self.difficulty]["seconds"]

    @property
    def finished(self):
        return self.tracker.answered >= self.total_questions

    def next_question(self):
        if self.finished:
            return None
        self.question = generate_question(self.difficulty)
        self.question_number += 1
        self.answered_current = False
        return self.question

    def submit(self, answer):
        if self.question is None or self.answered_current:
            raise RuntimeError("No open question to answer.")
        expected = compute_correct_answer(self.question)
        ok = normalize_answer(answer) == normalize_answer(expected)
        self.tracker.record(ok)
        self.answered_current = True
        self.history.append((self.question, answer, expected, ok))
        return AnswerResult(ok, expected, answer)
