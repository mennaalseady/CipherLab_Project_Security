import math
import itertools


# Convert letters to numbers (A=0, B=1, ..., Z=25)
def nums(t):
    return [ord(c) - 65 for c in t.upper() if "A" <= c <= "Z"]


# Convert numbers to letters
def txt(n):
    return "".join(chr(x % 26 + 65) for x in n)


# Calculate determinant of any square matrix
def det(matrix):
    n = len(matrix)

    if n == 1:
        return matrix[0][0]

    if n == 2:
        return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]

    result = 0

    for j in range(n):
        minor = [
            row[:j] + row[j + 1:]
            for row in matrix[1:]
        ]

        result += ((-1) ** j) * matrix[0][j] * det(minor)

    return result


# Check if matrix is invertible modulo 26
def valid(k):
    return math.gcd(det(k), 26) == 1


# Calculate matrix inverse modulo 26
def inverse(k):
    n = len(k)
    determinant = det(k)

    if math.gcd(determinant, 26) != 1:
        raise ValueError("Matrix has no inverse modulo 26.")

    det_inv = pow(determinant, -1, 26)

    if n == 1:
        return [[det_inv]]

    cofactors = []

    for i in range(n):
        row = []

        for j in range(n):
            minor = [
                r[:j] + r[j + 1:]
                for index, r in enumerate(k)
                if index != i
            ]

            cofactor = ((-1) ** (i + j)) * det(minor)
            row.append(cofactor)

        cofactors.append(row)

    # Transpose cofactor matrix (Adjugate)
    adjugate = [
        [cofactors[j][i] for j in range(n)]
        for i in range(n)
    ]

    return [
        [(det_inv * adjugate[i][j]) % 26 for j in range(n)]
        for i in range(n)
    ]


# Apply key matrix to text
def apply(n, k, show=False):
    size = len(k)

    n = n.copy()

    # Add X padding if needed
    while len(n) % size != 0:
        n.append(23)

    out = []

    for i in range(0, len(n), size):
        block = n[i:i + size]

        result = [
            sum(k[r][j] * block[j] for j in range(size)) % 26
            for r in range(size)
        ]

        if show:
            print(f"Block {txt(block)} -> Result: {txt(result)}")

        out.extend(result)

    return out


# Encryption
def encrypt(t, k, show=False):
    if not valid(k):
        raise ValueError("Invalid Key Matrix.")

    return txt(apply(nums(t), k, show))


# Decryption
def decrypt(c, k, show=False):
    if not valid(k):
        raise ValueError("Invalid Key Matrix.")

    return txt(apply(nums(c), inverse(k), show))


# Recover key matrix
def recover(p, c):
    p = nums(p)
    c = nums(c)

    if len(p) != len(c):
        raise ValueError("Plaintext and ciphertext must have equal length.")

    if not p:
        raise ValueError("Text cannot be empty.")

    # Try possible matrix sizes
    for size in range(2, math.isqrt(len(p)) + 1):

        if size * size > len(p):
            continue

        plain = p[:]
        cipher = c[:]

        while len(plain) % size != 0:
            plain.append(23)
            cipher.append(23)

        blocks = len(plain) // size

        if blocks < size:
            continue

        for indices in itertools.combinations(range(blocks), size):

            P = [
                [plain[index * size + j] for index in indices]
                for j in range(size)
            ]

            C = [
                [cipher[index * size + j] for index in indices]
                for j in range(size)
            ]

            if valid(P):

                P_inv = inverse(P)

                K = [
                    [
                        sum(C[i][t] * P_inv[t][j] for t in range(size)) % 26
                        for j in range(size)
                    ]
                    for i in range(size)
                ]

                if valid(K) and apply(plain, K) == cipher:
                    return K

    raise ValueError("Key recovery failed.")


# Read key matrix automatically
def parse_key():
    raw = input("Enter Key Matrix numbers: ").strip()

    values = [int(x) for x in raw.replace(",", " ").split()]

    size = math.isqrt(len(values))

    if size * size != len(values):
        raise ValueError("Number of elements must form a square matrix.")

    if size < 2:
        raise ValueError("Key matrix must be at least 2x2.")

    return [
        values[i:i + size]
        for i in range(0, len(values), size)
    ]


# Main program
def main():

    while True:

        print("\n=== Hill Cipher ===")
        print("1. Encrypt")
        print("2. Decrypt")
        print("3. Recover Key")
        print("4. Exit")

        ch = input("Choose: ").strip()

        try:

            if ch == "4":
                print("Goodbye!")
                break

            elif ch == "1":

                t = input("Text: ")
                k = parse_key()

                print("Key Matrix:", k)
                print("Ciphertext:", encrypt(t, k, show=True))

            elif ch == "2":

                c = input("Ciphertext: ")
                k = parse_key()

                print("Key Matrix:", k)
                print("Plaintext:", decrypt(c, k, show=True))

            elif ch == "3":

                p = input("Plaintext: ")
                c = input("Ciphertext: ")

                print("Recovered Key:", recover(p, c))

            else:
                print("Invalid choice.")

        except Exception as e:
            print("Error:", e)


if __name__ == "__main__":
    main()