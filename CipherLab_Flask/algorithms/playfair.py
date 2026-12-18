
# Playfair Cipher Algorithm
def playfair_encrypt(plaintext, key):
    key = key.upper().replace("J", "I")
    plaintext = plaintext.upper().replace("J", "I")
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    letters = ""
    for char in key + alphabet:
        if char.isalpha() and char not in letters:
            letters += char
    matrix = [list(letters[i:i+5]) for i in range(0, 25, 5)]
    text = ""
    for char in plaintext:
        if char.isalpha():
            text += char
    prepared = ""
    i = 0
    while i < len(text):
        if i + 1 == len(text):
            prepared += text[i] + ("X" if text[i] != "X" else "Q")
            i += 1

        elif text[i] == text[i+1]:
            prepared += text[i] + ("X" if text[i] != "X" else "Q")
            i += 1

        else:
            prepared += text[i:i+2]
            i += 2

    result = ""

    for i in range(0, len(prepared), 2):
        a, b = prepared[i], prepared[i+1]

        for r in range(5):
            for c in range(5):
                if matrix[r][c] == a:
                    r1, c1 = r, c
                if matrix[r][c] == b:
                    r2, c2 = r, c

        if r1 == r2:
            result += matrix[r1][(c1+1) % 5]
            result += matrix[r2][(c2+1) % 5]

        elif c1 == c2:
            result += matrix[(r1+1) % 5][c1]
            result += matrix[(r2+1) % 5][c2]

        else:
            result += matrix[r1][c2]
            result += matrix[r2][c1]

    return result

def playfair_decrypt(ciphertext, key):
    key = key.upper().replace("J", "I")
    ciphertext = ciphertext.upper().replace("J", "I")
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
    letters = ""

    for char in key + alphabet:
        if char.isalpha() and char not in letters:
            letters += char

    matrix = [list(letters[i:i+5]) for i in range(0, 25, 5)]

    text = ""
    for char in ciphertext:
        if char.isalpha():
            text += char

    if len(text) % 2 != 0:
        return "Invalid ciphertext length!"

    result = ""

    for i in range(0, len(text), 2):
        a, b = text[i], text[i+1]

        for r in range(5):
            for c in range(5):
                if matrix[r][c] == a:
                    r1, c1 = r, c
                if matrix[r][c] == b:
                    r2, c2 = r, c

        if r1 == r2:
            result += matrix[r1][(c1-1) % 5]
            result += matrix[r2][(c2-1) % 5]

        elif c1 == c2:
            result += matrix[(r1-1) % 5][c1]
            result += matrix[(r2-1) % 5][c2]

        else:
            result += matrix[r1][c2]
            result += matrix[r2][c1]

    return result


def main():
    print("=== Playfair Cipher ===")
    print("Playfair Cipher is an encryption algorithm")
    print("that encrypts letters in pairs using a 5x5 matrix.")

    print("\n1. Encrypt")
    print("2. Decrypt")

    choice = input("Choose an option: ")

    if choice == "1":
        plaintext = input("Enter your text: ")
        key = input("Enter key: ")

        result = playfair_encrypt(plaintext, key)
        print("Encrypted text:", result)

    elif choice == "2":
        ciphertext = input("Enter encrypted text: ")
        key = input("Enter key: ")

        result = playfair_decrypt(ciphertext, key)
        print("Decrypted text:", result)

    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
