import math
import random

def modinv(a, m):
    return pow(a, -1, m)


def gen_keys(p=None, q=None, e=65537):
    primes = [
        61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149,
        151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241,
    ]
    if p is None or q is None:
        p, q = random.sample(primes, 2)
    if p == q or not (math.gcd(p, 1) == 1 and p > 1 and q > 1):
        raise ValueError("p and q must be distinct primes.")
    n = p * q
    phi = (p - 1) * (q - 1)
    if math.gcd(e, phi) != 1:
        for cand in [3, 5, 17, 257, 65537]:
            if cand < phi and math.gcd(cand, phi) == 1:
                e = cand
                break
        else:
            e = next(x for x in range(3, phi, 2) if math.gcd(x, phi) == 1)
    d = modinv(e, phi)
    return (e, n), (d, n), (p, q, phi)


def to_blocks(text, n):
    # Each character (0..255) must be < n
    vals = [ord(c) for c in text]
    if any(v >= n for v in vals):
        raise ValueError(f"Character value too large for modulus n={n}. Use larger primes.")
    return vals


def from_blocks(blocks):
    return "".join(chr(x) for x in blocks)


def encrypt(text, pub_key, show=False):
    e, n = pub_key
    blocks = to_blocks(text, n)
    out = []
    for m in blocks:
        c = pow(m, e, n)
        if show:
            print(f"Char '{chr(m)}' ({m}) -> Cipher block: {c}")
        out.append(c)
    return out


def decrypt(cipher_blocks, priv_key, show=False):
    d, n = priv_key
    out = []
    for c in cipher_blocks:
        if c >= n:
            raise ValueError(f"Cipher block {c} is >= n ({n}).")
        m = pow(c, d, n)
        if show:
            print(f"Cipher block {c} -> Plain ({m}) '{chr(m)}'")
        out.append(m)
    return from_blocks(out)


def recover_private_key(e, n):
    # Educational factorization for small n
    for i in range(2, math.isqrt(n) + 1):
        if n % i == 0:
            p, q = i, n // i
            phi = (p - 1) * (q - 1)
            if math.gcd(e, phi) == 1:
                return modinv(e, phi), (p, q, phi)
    raise ValueError("Could not factor n within search range.")


def parse_pair(prompt_text):
    raw = input(prompt_text).strip()
    parts = [int(x) for x in raw.replace(",", " ").split()]
    if len(parts) != 2:
        raise ValueError("Enter exactly 2 integers.")
    return parts[0], parts[1]


def parse_cipher():
    raw = input("Cipher blocks (e.g. 123 456 789): ").strip()
    return [int(x) for x in raw.replace(",", " ").split()]


def main():
    pub, priv = None, None
    while True:
        print("\n=== RSA Cipher ===")
        print("1. Generate Keys\n2. Encrypt\n3. Decrypt\n4. Recover Private Key (small n)\n5. Exit")
        ch = input("Choose: ").strip()
        try:
            if ch == "5":
                break
            elif ch == "1":
                raw = input("Enter p q (or press Enter for random small primes): ").strip()
                if raw:
                    parts = [int(x) for x in raw.replace(",", " ").split()]
                    if len(parts) != 2:
                        raise ValueError("Enter two primes p and q.")
                    pub, priv, info = gen_keys(parts[0], parts[1])
                else:
                    pub, priv, info = gen_keys()
                print(f"Primes (p, q): {info[0], info[1]} | phi(n): {info[2]}")
                print(f"Public Key (e, n):  {pub}")
                print(f"Private Key (d, n): {priv}")
            elif ch == "2":
                text = input("Text: ")
                use_cur = pub is not None and input(f"Use current public key {pub}? (y/n): ").strip().lower() == "y"
                k = pub if use_cur else parse_pair("Enter public key e n: ")
                c_blocks = encrypt(text, k, show=True)
                print("Ciphertext blocks:", c_blocks)
            elif ch == "3":
                c_blocks = parse_cipher()
                use_cur = priv is not None and input(f"Use current private key {priv}? (y/n): ").strip().lower() == "y"
                k = priv if use_cur else parse_pair("Enter private key d n: ")
                print("Plaintext:", decrypt(c_blocks, k, show=True))
            elif ch == "4":
                e, n = parse_pair("Enter public key e n: ")
                d, info = recover_private_key(e, n)
                print(f"Factored (p, q): {info[0], info[1]} | Recovered d: {d} | Private Key: {(d, n)}")
            else:
                print("Invalid choice.")
        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()