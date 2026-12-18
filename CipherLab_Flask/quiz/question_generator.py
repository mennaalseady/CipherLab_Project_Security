"""Random question + key generation for the quiz.

Keys are generated here, but the *answers* are never stored: the correct
ciphertext is always computed on demand by the original algorithm functions
(through services.cipher_service).
"""
import random
import string
from dataclasses import dataclass

from services import cipher_service as svc
from utils.helpers import format_matrix, matrix_to_key_string
from utils.validation import letters_only

DIFFICULTIES = ("Easy", "Medium", "Hard")

# (algorithms, word list, seconds per question, description)
LEVELS = {
    "Easy": dict(
        algorithms=["caesar", "rail_fence", "otp"],
        words=["CAT", "SUN", "KEY", "BOX", "CODE", "DATA", "LOCK", "HACK", "FILE", "BYTE", "WIFI", "PORT"],
        seconds=60,
        description="Short words (3-4 letters), small shifts, 2 rails. Caesar, Rail Fence and One-Time Pad.",
    ),
    "Medium": dict(
        algorithms=["caesar", "monoalphabetic", "rail_fence", "hill", "otp"],
        words=["SECRET", "TOKEN", "SHIELD", "BINARY", "SERVER", "CIPHER", "ROUTER", "PHISH", "VIRUS", "LOGIN"],
        seconds=120,
        description="Medium words (5-6 letters), bigger shifts, keyword alphabets, 3 rails and Hill matrices.",
    ),
    "Hard": dict(
        algorithms=list(svc.ALGORITHM_IDS),
        words=["PASSWORD", "FIREWALL", "NETWORK", "SECURITY", "PROTOCOL", "ENCRYPT", "DATABASE",
               "MALWARE", "KEYBOARD", "HANDSHAKE"],
        seconds=240,
        description="Long words (7-9 letters), all six algorithms, shuffled alphabets, Playfair keywords, up to 5 rails.",
    ),
}

PLAYFAIR_KEYWORDS = ["MONARCHY", "SECURITY", "PLAYFAIR", "CIPHER", "NETWORK", "FIREWALL", "KEYWORD", "SHIELD"]
MONO_KEYWORDS = ["SECURITY", "CRYPTO", "KEYBOARD", "NETWORK", "PASSWORD", "FIREWALL"]


@dataclass
class Question:
    alg_id: str
    plaintext: str
    key: str            # exactly what is passed to the cipher service
    key_display: str    # how the key is shown to the student
    difficulty: str

    @property
    def algorithm(self):
        return svc.ALGORITHMS[self.alg_id]


def _keyword_alphabet(word):
    seen = ""
    for ch in word + string.ascii_uppercase:
        if ch not in seen:
            seen += ch
    return seen


def _random_hill_key(rng, low, high):
    while True:
        m = [[rng.randint(low, high), rng.randint(low, high)],
             [rng.randint(low, high), rng.randint(low, high)]]
        if svc.hill_key_is_valid(m):
            return matrix_to_key_string(m)


def generate_key(alg_id, text="", difficulty="Medium", rng=random):
    """Return a key string that is valid for ``alg_id`` (used by the quiz and
    by the 'Random key' button)."""
    difficulty = difficulty if difficulty in LEVELS else "Medium"
    n = len(letters_only(text)) or 8

    if alg_id == "caesar":
        high = {"Easy": 5, "Medium": 25, "Hard": 25}[difficulty]
        return str(rng.randint(1, high))
    if alg_id == "monoalphabetic":
        if difficulty == "Hard":
            letters = list(string.ascii_uppercase)
            while True:
                rng.shuffle(letters)
                if all(a != b for a, b in zip(letters, string.ascii_uppercase)):
                    return "".join(letters)
        return _keyword_alphabet(rng.choice(MONO_KEYWORDS))
    if alg_id == "playfair":
        return rng.choice(PLAYFAIR_KEYWORDS)
    if alg_id == "rail_fence":
        high = {"Easy": 2, "Medium": 3, "Hard": 5}[difficulty]
        high = max(2, min(high, len(text) - 1 if len(text) > 2 else 2))
        low = 2 if difficulty != "Hard" else min(3, high)
        return str(rng.randint(low, high))
    if alg_id == "hill":
        low, high = {"Easy": (1, 5), "Medium": (1, 9), "Hard": (0, 25)}[difficulty]
        return _random_hill_key(rng, low, high)
    if alg_id == "otp":
        return svc.otp_generate_key(n)       # the original generate_key
    raise ValueError(f"Unknown algorithm: {alg_id}")


def display_key(alg_id, key):
    if alg_id == "hill":
        return format_matrix(svc.parse_hill_key(key))
    if alg_id == "rail_fence":
        return f"{key} rails"
    return key


def generate_question(difficulty="Easy", rng=random):
    level = LEVELS[difficulty]
    alg_id = rng.choice(level["algorithms"])
    word = rng.choice(level["words"])
    key = generate_key(alg_id, word, difficulty, rng)
    return Question(alg_id, word, key, display_key(alg_id, key), difficulty)
