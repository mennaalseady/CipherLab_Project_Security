"""Logic tests (no GUI needed).  Run from the CipherLab folder:

    python -m unittest discover -s tests -v
"""
import hashlib
import json
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from quiz.question_generator import DIFFICULTIES, generate_key, generate_question   # noqa: E402
from quiz.quiz_manager import QuizSession, compute_correct_answer, normalize_answer  # noqa: E402
from quiz.scoring import ScoreTracker                                               # noqa: E402
from services import cipher_service as svc                                         # noqa: E402
from utils.validation import CipherError                                            # noqa: E402

CASES = {
    "caesar": ("HELLO", "3", "KHOOR"),
    "monoalphabetic": ("HELLO", "QWERTYUIOPASDFGHJKLZXCVBNM", "ITSSG"),
    "playfair": ("HELLO", "MONARCHY", "CFSUPM"),
    "rail_fence": ("WEAREDISCOVERED", "3", "WECRERDSOEEAIVD"),
    "hill": ("HELP", "3 3 2 5", "HIAT"),
    "otp": ("HELLO", "XMCKL", "EQNVZ"),
}


class OriginalFilesUnchanged(unittest.TestCase):
    def test_checksums(self):
        with open(os.path.join(ROOT, "tests", "original_checksums.json")) as f:
            expected = json.load(f)
        for name, digest in expected.items():
            with open(os.path.join(ROOT, "algorithms", name), "rb") as fh:
                self.assertEqual(hashlib.sha256(fh.read()).hexdigest(), digest, f"{name} was modified!")


class Ciphers(unittest.TestCase):
    def test_encrypt_known_values(self):
        for alg, (pt, key, ct) in CASES.items():
            self.assertEqual(svc.encrypt(alg, pt, key).text, ct, alg)

    def test_decrypt_roundtrip(self):
        for alg, (pt, key, ct) in CASES.items():
            out = svc.decrypt(alg, ct, key).text
            if alg == "playfair":
                self.assertEqual(out, "HELXLO")          # filler X is part of Playfair
            else:
                self.assertEqual(out, pt, alg)

    def test_recovery_reproduces_ciphertext(self):
        for alg, (pt, key, ct) in CASES.items():
            if alg == "playfair":
                self.assertEqual(svc.recover_key(alg, pt, ct).status, "unsupported")
                continue
            res = svc.recover_key(alg, pt, ct)
            self.assertTrue(res.has_key, alg)
            if alg in ("caesar", "rail_fence", "hill", "otp"):
                self.assertEqual(svc.encrypt(alg, pt, res.key_text).text, ct, alg)

    def test_mono_partial_key_is_reported(self):
        ct = svc.encrypt("monoalphabetic", "HELLO", CASES["monoalphabetic"][1]).text
        self.assertEqual(svc.recover_key("monoalphabetic", "HELLO", ct).status, "partial")

    def test_mono_full_key(self):
        key = CASES["monoalphabetic"][1]
        pt = "THEQUICKBROWNFOXJUMPSOVERTHELAZYDOG"
        res = svc.recover_key("monoalphabetic", pt, svc.encrypt("monoalphabetic", pt, key).text)
        self.assertEqual((res.status, res.key_text), ("found", key))

    def test_otp_auto_pad(self):
        r = svc.encrypt("otp", "HELLO WORLD", "")
        self.assertEqual(len(r.key), 10)
        self.assertEqual(svc.decrypt("otp", r.text, r.key).text, "HELLOWORLD")

    def test_invalid_inputs(self):
        bad = [("caesar", "", "3"), ("caesar", "HI", "x"), ("monoalphabetic", "HI", "ABC"),
               ("hill", "HI", "2 4 6 8"), ("hill", "HI", "1 2"), ("otp", "HI", "ABC"),
               ("otp", "H1", "AB"), ("rail_fence", "HELLO", "1"), ("playfair", "HI", ""),
               ("caesar", "مرحبا", "3")]
        for alg, text, key in bad:
            with self.assertRaises(CipherError, msg=(alg, text, key)):
                svc.encrypt(alg, text, key)
        with self.assertRaises(CipherError):
            svc.decrypt("hill", "ABC", "3 3 2 5")
        with self.assertRaises(CipherError):
            svc.decrypt("playfair", "ABC", "KEY")


class Quiz(unittest.TestCase):
    def test_generated_keys_are_valid_for_every_algorithm_and_level(self):
        rng = random.Random(1)
        for diff in DIFFICULTIES:
            for _ in range(300):
                q = generate_question(diff, rng)
                out = svc.encrypt(q.alg_id, q.plaintext, q.key)       # must never raise
                self.assertTrue(out.text)

    def test_random_key_button_keys_valid(self):
        for alg in svc.ALGORITHM_IDS:
            for diff in DIFFICULTIES:
                for text in ("", "HI", "HELLO WORLD"):
                    key = generate_key(alg, text, diff)
                    svc.encrypt(alg, text or "HELLO", key) if alg != "otp" else None

    def test_difficulty_changes_questions(self):
        rng = random.Random(2)
        easy = {generate_question("Easy", rng).alg_id for _ in range(200)}
        hard = {generate_question("Hard", rng).alg_id for _ in range(200)}
        self.assertNotIn("playfair", easy)
        self.assertIn("playfair", hard)
        self.assertLess(len(easy), len(hard))

    def test_scoring(self):
        s = QuizSession("Medium", 4)
        for i in range(4):
            q = s.next_question()
            s.submit(compute_correct_answer(q).lower() if i < 3 else "WRONG")
        self.assertTrue(s.finished)
        self.assertEqual((s.tracker.correct, s.tracker.incorrect, s.tracker.percentage), (3, 1, 75))

    def test_answer_normalisation(self):
        self.assertEqual(normalize_answer(" k h o o r "), "KHOOR")

    def test_feedback_levels(self):
        self.assertTrue(ScoreTracker.feedback(100) != ScoreTracker.feedback(10))


if __name__ == "__main__":
    unittest.main()
