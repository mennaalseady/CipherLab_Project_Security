"""Bridge between the GUI and the ORIGINAL algorithm files.

Every encryption, decryption and key-recovery computation is delegated to the
functions in ``algorithms/`` (caeser.py, monoalphabetic.py, playfair.py,
rail_fence.py, hill_cipher_single.py and One-time-pad.ipynb). This module only
validates input, converts the key typed by the user into the format those
functions expect, and interprets what they return.
"""
from dataclasses import dataclass, field
from typing import List

from algorithms import caeser, hill_cipher_single as hill, monoalphabetic as mono
from algorithms import playfair, rail_fence
from services.otp_loader import load_otp
from utils.validation import (CipherError, letters_only, parse_hill_key, parse_int,
                              require_ascii_letters_only, require_text)
from utils.helpers import format_matrix, matrix_to_key_string

otp = load_otp()


# --------------------------------------------------------------------------- #
# Algorithm catalogue (descriptive metadata only - no cipher logic)
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class AlgorithmInfo:
    id: str
    name: str
    icon: str
    type: str
    key_type: str
    key_label: str
    key_hint: str
    short: str
    how_it_works: str
    example_plain: str
    example_key: str
    quiz_hint: str = ""
    supports_recovery: bool = True


ALGORITHMS = {a.id: a for a in [
    AlgorithmInfo(
        "caesar", "Caesar Cipher", "🏛", "Monoalphabetic substitution (shift)",
        "Integer shift (e.g. 3)", "Shift", "Whole number, e.g. 3",
        "Shifts every letter of the alphabet by a fixed number of positions.",
        "Each letter is moved forward by the key in the alphabet (A->D when the shift is 3). "
        "After Z it wraps around to A. Decryption shifts backwards. C = (P + K) mod 26.",
        "HELLO", "3",
        "Shift every letter forward by the key; the alphabet wraps around after Z."),
    AlgorithmInfo(
        "monoalphabetic", "Monoalphabetic Substitution", "🔤", "Substitution",
        "26-letter permutation of the alphabet", "Substitution alphabet",
        "26 different letters, e.g. QWERTYUIOPASDFGHJKLZXCVBNM",
        "Replaces every letter with a fixed different letter taken from a key alphabet.",
        "The key is a rearranged alphabet. The letter at position i of A-Z is replaced by the key "
        "letter at position i. Decryption looks the letter up in the key and maps it back.",
        "HELLO", "QWERTYUIOPASDFGHJKLZXCVBNM",
        "Replace the i-th letter of A-Z with the i-th letter of the key alphabet."),
    AlgorithmInfo(
        "playfair", "Playfair Cipher", "🧩", "Polygraphic substitution (digraphs)",
        "Keyword used to fill a 5x5 matrix", "Keyword", "A keyword, e.g. MONARCHY",
        "Encrypts pairs of letters using a 5x5 matrix built from a keyword.",
        "The keyword (without repeated letters, J merged into I) followed by the rest of the alphabet "
        "fills a 5x5 grid. Each letter pair is replaced: same row -> letters to the right, same column "
        "-> letters below, otherwise -> the rectangle corners. Repeated letters in a pair are split "
        "with X and an odd text is padded with X.",
        "HELLO", "MONARCHY",
        "Build the 5x5 key square (J=I). Split into pairs (double letters get an X, odd length gets an X), "
        "then apply the row / column / rectangle rules.",
        supports_recovery=False),
    AlgorithmInfo(
        "rail_fence", "Rail Fence Cipher", "🚧", "Transposition",
        "Number of rails (integer >= 2)", "Rails", "Whole number >= 2, e.g. 3",
        "Writes the message in a zig-zag over several rails and reads it rail by rail.",
        "The text is written diagonally down and up across the chosen number of rails. The ciphertext "
        "is obtained by reading each rail from left to right, rail 1 first. Letters are only "
        "rearranged, never changed.",
        "WEAREDISCOVERED", "3",
        "Write the word in a zig-zag over the given rails, then read the rails top to bottom."),
    AlgorithmInfo(
        "hill", "Hill Cipher ", "🧮", "Polygraphic substitution (linear algebra)",
        "invertible matrix modulo 26", "Key matrix",
        "4 numbers, e.g. 3 3 2 5 ",
        "Encrypts pairs of letters by multiplying them with a 2x2 key matrix modulo 26.",
        "Letters become numbers (A=0 ... Z=25) and are grouped in pairs. Each pair is multiplied by the "
        "key matrix and reduced mod 26. The matrix must be invertible mod 26 (determinant coprime to 26) "
        "so that the inverse matrix can decrypt. An odd text is padded with X.",
        "HELP", "3 3 2 5",
        "Use A=0..Z=25. Multiply each letter pair (as a column) by the key matrix mod 26. "
        "Odd length is padded with X."),
    AlgorithmInfo(
        "otp", "One-Time Pad (OTP / Vernam)", "🔐", "Stream cipher (perfect secrecy)",
        "Random letters, same length as the message", "Pad (key)",
        "Letters only, same length as the message",
        "Adds a truly random key, as long as the message, letter by letter.",
        "Each letter is converted to a number and the key letter is added modulo 26: C = (P + K) mod 26. "
        "With a random key that is as long as the message and never reused it gives perfect secrecy.",
        "HELLO", "XMCKL",
        "Add each key letter to the matching plaintext letter modulo 26 (A=0..Z=25)."),
]}

ALGORITHM_IDS = list(ALGORITHMS)


def name_to_id(name):
    for a in ALGORITHMS.values():
        if a.name == name:
            return a.id
    raise CipherError("Please choose an algorithm.")


def algorithm_names():
    return [a.name for a in ALGORITHMS.values()]


# --------------------------------------------------------------------------- #
# Result containers
# --------------------------------------------------------------------------- #
@dataclass
class OperationResult:
    text: str
    key: str = ""
    notes: List[str] = field(default_factory=list)


@dataclass
class RecoveryResult:
    status: str                      # found | multiple | partial | failed | unsupported
    key_text: str = ""
    message: str = ""
    details: List[str] = field(default_factory=list)

    @property
    def has_key(self):
        return self.status in ("found", "multiple", "partial") and bool(self.key_text)


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def _check_message(text, what):
    require_text(text, what)
    require_ascii_letters_only(text, what)


def _hill_matrix(raw):
    m = parse_hill_key(raw)
    if not hill_key_is_valid(m):
        raise CipherError(
            "Invalid Hill key: the matrix has no inverse modulo 26 "
            "(its determinant must be coprime with 26, i.e. not even and not a multiple of 13)."
        )
    return m


def hill_key_is_valid(matrix):
    """True when the matrix is invertible modulo 26 (uses the Hill file's own valid())."""
    try:
        return bool(hill.valid(matrix))
    except (ValueError, TypeError):
        return False


def otp_generate_key(length):
    return otp.generate_key(length)


def _otp_clean(text, what):
    require_text(text, what)
    for ch in text:
        if not ch.isspace() and not (ch.isascii() and ch.isalpha()):
            raise CipherError(
                f"One-Time Pad accepts English letters only (no digits or symbols). Found '{ch}' in the {what}."
            )
    return letters_only(text)




# --------------------------------------------------------------------------- #
# Encryption
# --------------------------------------------------------------------------- #
def encrypt(alg_id, text, key_raw):
    if alg_id == "rail_fence":
        text = "".join(text.split())
        _check_message(text, "plaintext")
    elif alg_id != "otp":
        _check_message(text, "plaintext")

    notes = []
    if alg_id == "caesar":
        shift = parse_int(key_raw, "shift key")
        if not 0 <= shift <= 25:
            notes.append(f"Shift {shift} is equivalent to {shift % 26} (mod 26).")
        return OperationResult(caeser.caesar_encrypt(text, shift), str(shift), notes)

    if alg_id == "monoalphabetic":
        key = (key_raw or "").strip()
        if not mono.validate_key(key):
            raise CipherError("Invalid key! Use 26 different English letters (a permutation of the alphabet).")
        return OperationResult(mono.mono_encrypt(text, key), key.upper(), notes)

    if alg_id == "playfair":
        key = require_text(key_raw, "keyword").strip()
        require_ascii_letters_only(key, "keyword")
        if not letters_only(key):
            raise CipherError("The keyword must contain at least one letter.")
        if not letters_only(text):
            raise CipherError("The plaintext must contain at least one letter.")
        notes.append("Playfair works on letters only: spaces/symbols are removed, J is treated as I, "
                     "double letters are separated with X and an odd text is padded with X.")
        return OperationResult(playfair.playfair_encrypt(text, key), key.upper(), notes)

    if alg_id == "rail_fence":
        rails = parse_int(key_raw, "number of rails")
        if rails < 2:
            raise CipherError("The number of rails must be at least 2.")
        if rails >= len(text):
            notes.append("The number of rails is not smaller than the text length, so the original "
                         "function leaves the text unchanged. Use fewer rails.")
        return OperationResult(rail_fence.rail_fence_encrypt(text, rails), str(rails), notes)

    if alg_id == "hill":
        m = _hill_matrix(key_raw)
        clean = letters_only(text)
        if not clean:
            raise CipherError("The plaintext must contain at least one letter.")
        if len(clean) % len(m):
            notes.append(f"The letter count is not a multiple of {len(m)}: the original function padded the text with X.")
        notes.append("Only letters are encrypted (spaces/symbols removed, output in uppercase).")
        try:
            out = hill.encrypt(text, m)
        except ValueError as e:
            raise CipherError(str(e))
        return OperationResult(out, matrix_to_key_string(m), notes)

    if alg_id == "otp":
        clean = _otp_clean(text, "plaintext")
        if not clean:
            raise CipherError("Please enter the plaintext.")
        key = letters_only(key_raw or "")
        if (key_raw or "").strip() and any(not c.isspace() and not (c.isascii() and c.isalpha()) for c in key_raw):
            raise CipherError("The pad must contain English letters only.")
        if not key:
            key = otp.generate_key(len(clean))
            notes.append("No pad was entered, so a random pad was generated with the original "
                         "generate_key function. Keep it: it is required to decrypt.")
        elif len(key) != len(clean):
            raise CipherError(f"The pad length ({len(key)}) must equal the message length ({len(clean)}). "
                              "Leave the key empty to generate a random pad automatically.")
        if clean != text:
            notes.append("Spaces were removed and letters converted to uppercase.")
        return OperationResult(otp.encrypt(clean, key), key, notes)

    raise CipherError("Unknown algorithm.")


# --------------------------------------------------------------------------- #
# Decryption
# --------------------------------------------------------------------------- #
def decrypt(alg_id, text, key_raw):
    if alg_id == "rail_fence":
        text = "".join(text.split())
        _check_message(text, "ciphertext")
    elif alg_id != "otp":
        _check_message(text, "ciphertext")

    notes = []
    if alg_id == "caesar":
        shift = parse_int(key_raw, "shift key")
        return OperationResult(caeser.caesar_decrypt(text, shift), str(shift), notes)

    if alg_id == "monoalphabetic":
        key = (key_raw or "").strip()
        if not mono.validate_key(key):
            raise CipherError("Invalid key! Use 26 different English letters (a permutation of the alphabet).")
        return OperationResult(mono.mono_decrypt(text, key), key.upper(), notes)

    if alg_id == "playfair":
        key = require_text(key_raw, "keyword").strip()
        require_ascii_letters_only(key, "keyword")
        if not letters_only(key):
            raise CipherError("The keyword must contain at least one letter.")
        if len(letters_only(text)) % 2:
            raise CipherError("Invalid ciphertext length: Playfair ciphertext has an even number of letters.")
        if not letters_only(text):
            raise CipherError("The ciphertext must contain at least one letter.")
        notes.append("The result is exactly what the cipher decrypts to: it may contain the filler X "
                     "letters added during encryption, and J appears as I.")
        return OperationResult(playfair.playfair_decrypt(text, key), key.upper(), notes)

    if alg_id == "rail_fence":
        rails = parse_int(key_raw, "number of rails")
        if rails < 2:
            raise CipherError("The number of rails must be at least 2.")
        if rails >= len(text):
            notes.append("The number of rails is not smaller than the text length, so the original "
                         "function returns the text unchanged.")
        return OperationResult(rail_fence.rail_fence_decrypt(text, rails), str(rails), notes)

    if alg_id == "hill":
        m = _hill_matrix(key_raw)
        clean = letters_only(text)
        if not clean:
            raise CipherError("The ciphertext must contain at least one letter.")
        if len(clean) % len(m):
            raise CipherError(f"Invalid ciphertext length: a Hill {len(m)}x{len(m)} ciphertext length must be a multiple of {len(m)}.")
        notes.append("The result may end with the filler letter X that was added during encryption.")
        try:
            out = hill.decrypt(text, m)
        except ValueError as e:
            raise CipherError(str(e))
        return OperationResult(out, matrix_to_key_string(m), notes)

    if alg_id == "otp":
        clean = _otp_clean(text, "ciphertext")
        if not clean:
            raise CipherError("Please enter the ciphertext.")
        key_raw = require_text(key_raw, "pad (key)")
        if any(not c.isspace() and not (c.isascii() and c.isalpha()) for c in key_raw):
            raise CipherError("The pad must contain English letters only.")
        key = letters_only(key_raw)
        if len(key) != len(clean):
            raise CipherError(f"The pad length ({len(key)}) must equal the ciphertext length ({len(clean)}).")
        return OperationResult(otp.decrypt(clean, key), key, notes)

    raise CipherError("Unknown algorithm.")


# --------------------------------------------------------------------------- #
# Key recovery
# --------------------------------------------------------------------------- #
def recover_key(alg_id, plain, cipher):
    if alg_id == "rail_fence":
        plain = "".join(plain.split())
        cipher = "".join(cipher.split())
    _check_both = lambda: (_check_message(plain, "original plaintext"),
                           _check_message(cipher, "ciphertext"))

    if alg_id == "playfair":
        return RecoveryResult(
            "unsupported",
            message=("Key recovery is not available for the Playfair cipher."),
            details=[
                "Your Playfair file has no key-recovery function, and the problem has no direct formula: "
                "the key is a scrambled 5x5 square, and many different squares can produce the same "
                "plaintext/ciphertext pair.",
                "Real attacks use guessing and statistical search (e.g. hill climbing) rather than a "
                "calculation, so no single trustworthy key can be shown.",
                "Tip: if you suspect a keyword, try it in the Encrypt page and compare the result.",
            ])

    if alg_id == "otp":
        if not (plain or "").strip() or not (cipher or "").strip():
            raise CipherError("Please enter both the original plaintext and the ciphertext.")
        p, c = _otp_clean(plain, "original plaintext"), _otp_clean(cipher, "ciphertext")
        if len(p) != len(c):
            return RecoveryResult("failed", message="The plaintext and ciphertext must have the same length.")
        key = otp.find_key(p, c)
        if otp.encrypt(p, key) != c:
            return RecoveryResult("failed", message="The recovered pad does not reproduce the ciphertext.")
        return RecoveryResult(
            "found", key, "Pad recovered: K = (C - P) mod 26.",
            ["Verified: encrypting the plaintext with this pad using the original encrypt function "
             "gives exactly your ciphertext.",
             "For a true one-time pad this pad is only valid for this one message - that is exactly "
             "why a pad must never be reused."])

    _check_both()

    if alg_id == "caesar":
        key = caeser.find_caesar_key(plain, cipher)
        if key is None:
            return RecoveryResult("failed", message="Cannot determine the key: no letters were found.")
        if caeser.caesar_encrypt(plain, key) != cipher:
            return RecoveryResult("failed", message="The texts do not match: no Caesar shift turns this "
                                                    "plaintext into this ciphertext.")
        return RecoveryResult(
            "found", str(key), f"Shift key found: {key}",
            ["Verified with the original caesar_encrypt function.",
             "The shift is unique modulo 26 (for example 3 and 29 are the same key)."])

    if alg_id == "monoalphabetic":
        mapping, msg = mono.find_mono_key(plain, cipher)
        if mapping is None:
            return RecoveryResult("failed", message=msg)
        if not mapping:
            return RecoveryResult("failed", message="No letters found, so no key information is available.")
        pairs = ", ".join(f"{p}->{mapping[p]}" for p in mono.alphabet if p in mapping)
        if len(mapping) == 26:
            key = "".join(mapping[p] for p in mono.alphabet)
            ok = mono.mono_encrypt(plain, key).upper() == cipher.upper()
            if not ok:
                return RecoveryResult("failed", message="The recovered key does not reproduce the ciphertext.")
            return RecoveryResult("found", key, "Complete key recovered.",
                                  ["Verified with the original mono_encrypt function."])
        unused = [c for c in mono.alphabet if c not in mapping.values()]
        filled = "".join(mapping.get(p) or unused.pop(0) for p in mono.alphabet)
        ok = mono.mono_encrypt(plain, filled).upper() == cipher.upper()
        details = [
            f"{len(mapping)} of 26 letters are known: {pairs}",
            "The remaining letters never appear in the plaintext, so their mapping cannot be determined "
            "- the key is NOT unique. Any assignment of the unused letters works.",
            f"One example of a full key that reproduces your ciphertext: {filled}"
            + ("  (verified with the original mono_encrypt)" if ok else ""),
        ]
        return RecoveryResult("partial", pairs, "Only part of the key can be determined from these texts.",
                              details)

    if alg_id == "rail_fence":
        key = rail_fence.find_rail_fence_key(plain, cipher)
        if key is None:
            return RecoveryResult("failed", message="No number of rails turns this plaintext into this ciphertext.")
        candidates = [r for r in range(2, len(plain) + 1)
                      if rail_fence.rail_fence_encrypt(plain, r) == cipher]
        if rail_fence.rail_fence_encrypt(plain, key) != cipher and key != 1:
            return RecoveryResult("failed", message="The texts do not match.")
        if key == 1 or plain == cipher:
            return RecoveryResult(
                "multiple", str(key),
                "The ciphertext equals the plaintext, so the text was not rearranged.",
                [f"Any number of rails that reproduces the text works: {candidates or [key]}."])
        if len(candidates) > 1:
            return RecoveryResult(
                "multiple", str(key), f"Rails found: {key} (not unique).",
                [f"These rail counts all give your ciphertext: {candidates}.",
                 "This happens with short texts; the smallest value is shown as the main answer."])
        return RecoveryResult("found", str(key), f"Number of rails found: {key}",
                              ["Verified with the original rail_fence_encrypt function."])

    if alg_id == "hill":
        p_letters, c_letters = letters_only(plain), letters_only(cipher)
        if not p_letters or not c_letters:
            return RecoveryResult("failed", message="Both texts must contain English letters.")
        if len(p_letters) != len(c_letters):
            return RecoveryResult("failed", message="The plaintext and ciphertext must have the same number of letters.")
        if len(p_letters) < 4:
            return RecoveryResult(
                "failed",
                message="At least 4 letters (2 letter pairs) are needed to solve for a 2x2 key matrix.")
        try:
            key = hill.recover(plain, cipher)
        except ValueError:
            key = None
        if key is None:
            return RecoveryResult(
                "failed",
                message="No valid key found. The texts do not match a Hill encryption, or the plaintext "
                        "blocks are not independent enough (their matrix has no inverse mod 26).")
        if hill.encrypt(plain, key) != c_letters:
            return RecoveryResult("failed", message="The recovered key does not reproduce the ciphertext.")
        n = len(key)
        return RecoveryResult(
            "found", matrix_to_key_string(key), "Key matrix recovered.",
            [format_matrix(key),
             "Verified with the original Hill encrypt function.",
             f"A {n}x{n} matrix was found. With only the minimum number of independent blocks the key is unique; "
             "with dependent data other keys might also fit, but this one reproduces your ciphertext."])

    raise CipherError("Unknown algorithm.")


# --------------------------------------------------------------------------- #
# Library examples (computed live with the original functions)
# --------------------------------------------------------------------------- #
def build_example(alg_id):
    info = ALGORITHMS[alg_id]
    enc = encrypt(alg_id, info.example_plain, info.example_key)
    dec = decrypt(alg_id, enc.text, info.example_key)
    return info.example_plain, info.example_key, enc.text, dec.text
