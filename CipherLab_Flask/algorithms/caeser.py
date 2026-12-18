# Caesar Cipher Algorithm

def caesar_encrypt(text, shift):
    result = ""

    for char in text:
        if char.isalpha():
            base = ord('A') if char.isupper() else ord('a')
            new_char = chr((ord(char) - base + shift) % 26 + base)
            result += new_char
        else:
            result += char

    return result


def caesar_decrypt(text, shift):
    return caesar_encrypt(text, -shift)


def find_caesar_key(plain_text, encrypted_text):
    for p, e in zip(plain_text, encrypted_text):
        if p.isalpha() and e.isalpha():
            base = ord('A') if p.isupper() else ord('a')
            encrypted_base = ord('A') if e.isupper() else ord('a')

            shift = (ord(e) - encrypted_base - (ord(p) - base)) % 26
            return shift

    return None


def main():
    print("=== Caesar Cipher ===")
    print("Caesar Cipher is an encryption algorithm")
    print("that shifts each letter by a fixed number of positions.")

    print("\n1. Encrypt")
    print("2. Decrypt")
    print("3. Find Shift Key")

    choice = input("Choose an option: ")

    if choice == "1":
        text = input("Enter your text: ")
        shift = int(input("Enter shift key: "))
        result = caesar_encrypt(text, shift)
        print("Encrypted text:", result)

    elif choice == "2":
        text = input("Enter your text: ")
        shift = int(input("Enter shift key: "))
        result = caesar_decrypt(text, shift)
        print("Decrypted text:", result)

    elif choice == "3":
        plain_text = input("Enter original text: ")
        encrypted_text = input("Enter encrypted text: ")

        key = find_caesar_key(plain_text, encrypted_text)

        if key is not None:
            if caesar_encrypt(plain_text, key) == encrypted_text:
                print("Shift Key:", key)
            else:
                print("The texts do not match.")
        else:
            print("Cannot determine the key (no alphabetic characters found).")

    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()