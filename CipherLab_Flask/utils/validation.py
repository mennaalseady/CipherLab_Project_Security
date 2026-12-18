"""Input validation helpers (GUI side only; no cipher logic here)."""


class CipherError(ValueError):
    """Raised with a student-friendly message when an input is invalid."""


def require_text(value, what="text"):
    if value is None or not str(value).strip():
        raise CipherError(f"Please enter the {what}.")
    return str(value)


def require_ascii_letters_only(value, what="text"):
    """Reject non-English letters (e.g. Arabic) which the original
    functions are not designed to handle."""
    for ch in value:
        if ch.isalpha() and not ("A" <= ch.upper() <= "Z" and ch.isascii()):
            raise CipherError(
                f"The {what} contains the letter '{ch}'. "
                "Only English letters (A-Z) are supported."
            )


def letters_only(value):
    """Uppercase English letters of a string (spaces/symbols removed)."""
    return "".join(c.upper() for c in value if c.isascii() and c.isalpha())


def parse_int(raw, what="key"):
    raw = (raw or "").strip()
    if not raw:
        raise CipherError(f"Please enter the {what}.")
    try:
        return int(raw)
    except ValueError:
        raise CipherError(f"The {what} must be a whole number (for example 3).")


def parse_hill_key(raw):
    """Parse a square Hill key (2x2 = 4 numbers, 3x3 = 9 numbers, ...) written as
    numbers ('7 9 7 16' / '7,9,7,16') or letters ('HILL'). Returns a list of rows."""
    import math
    raw = (raw or "").strip()
    if not raw:
        raise CipherError("Please enter the Hill key (4 numbers for 2x2, e.g. 3 3 2 5).")
    parts = raw.replace(",", " ").split()

    def to_matrix(values):
        size = math.isqrt(len(values))
        if size < 2 or size * size != len(values):
            return None
        return [values[i:i + size] for i in range(0, len(values), size)]

    try:
        m = to_matrix([int(p) for p in parts])
        if m:
            return m
    except ValueError:
        pass
    alpha = "".join(c for c in raw if c.isascii() and c.isalpha())
    if alpha and len(alpha) == len("".join(raw.split())):
        m = to_matrix([ord(c.upper()) - ord("A") for c in alpha])
        if m:
            return m
    raise CipherError("The Hill key must form a square matrix: 4 numbers (e.g. 3 3 2 5), "
                      "9 numbers for 3x3, or 4 letters (e.g. DDCF).")
