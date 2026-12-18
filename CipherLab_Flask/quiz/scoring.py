"""Score bookkeeping and feedback for the quiz."""


class ScoreTracker:
    def __init__(self, total_questions):
        self.total_questions = total_questions
        self.correct = 0
        self.incorrect = 0

    @property
    def answered(self):
        return self.correct + self.incorrect

    @property
    def score(self):
        return self.correct          # one point per correct answer

    @property
    def percentage(self):
        return round(100 * self.correct / self.total_questions) if self.total_questions else 0

    def record(self, is_correct):
        if is_correct:
            self.correct += 1
        else:
            self.incorrect += 1

    @staticmethod
    def feedback(percentage):
        if percentage == 100:
            return "🏆 Perfect score! You have mastered these ciphers."
        if percentage >= 80:
            return "🌟 Excellent work! You clearly understand the algorithms."
        if percentage >= 60:
            return "👍 Good job! Review the missed questions in the Algorithms Library and try again."
        if percentage >= 40:
            return "📘 Keep practising. Re-read how each algorithm works, then retry."
        return "🔁 Don't give up! Study the Algorithms Library and try an Easy quiz first."
