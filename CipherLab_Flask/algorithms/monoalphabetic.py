# Monoalphabetic Substitution Cipher

import string

alphabet = string.ascii_uppercase


def explain_algorithm():
    print("\n=== Monoalphabetic Cipher ===")
    print("Each letter is replaced by another fixed letter.")
    print("A substitution key defines the replacement alphabet.")
    print("The same key is used for encryption and decryption.")


def validate_key(key):
    key = key.upper()

    return (
        len(key) == 26
        and key.isalpha()
        and len(set(key)) == 26
    )


def mono_encrypt(text, key):
    key = key.upper()
    result = ""

    for char in text:
        if char.isalpha() and char.upper() in alphabet:
            index = alphabet.index(char.upper())
            new_char = key[index]

            if char.islower():
                new_char = new_char.lower()

            result += new_char
        else:
            result += char

    return result


def mono_decrypt(text, key):
    key = key.upper()
    result = ""

    for char in text:
        if char.isalpha() and char.upper() in alphabet:
            index = key.index(char.upper())
            new_char = alphabet[index]

            if char.islower():
                new_char = new_char.lower()

            result += new_char
        else:
            result += char

    return result


def find_mono_key(plain_text, encrypted_text):
    if len(plain_text) != len(encrypted_text):
        return None, "Texts must have the same length."

    mapping = {}
    reverse_mapping = {}

    for p, e in zip(plain_text.upper(),
                    encrypted_text.upper()):

        if p not in alphabet and e not in alphabet:
            if p != e:
                return None, "Texts do not match."
            continue

        if p not in alphabet or e not in alphabet:
            return None, "Texts do not match."

        if p in mapping and mapping[p] != e:
            return None, "Inconsistent substitution."

        if e in reverse_mapping and reverse_mapping[e] != p:
            return None, "Invalid substitution key."

        mapping[p] = e
        reverse_mapping[e] = p

    return mapping, "Key mapping found."


def main():
    explain_algorithm()

    print("\n1. Encrypt")
    print("2. Decrypt")
    print("3. Find key from two texts")

    choice = input("Choose an option: ")

    if choice in ("1", "2"):
        text = input("Enter your text: ")
        key = input("Enter 26-letter key: ")

        if not validate_key(key):
            print("Invalid key!")
            print("Use 26 different English letters.")
            return

        if choice == "1":
            print("Encrypted text:", mono_encrypt(text, key))
        else:
            print("Decrypted text:", mono_decrypt(text, key))

    elif choice == "3":
        plain = input("Enter original text: ")
        encrypted = input("Enter encrypted text: ")

        mapping, message = find_mono_key(plain, encrypted)
        print(message)

        if mapping is not None:
            print("Known letter mappings:")

            for p in alphabet:
                if p in mapping:
                    print(p, "->", mapping[p])

            if len(mapping) == 26:
                key = "".join(mapping[p] for p in alphabet)
                print("Complete key:", key)
            else:
                print("The full key cannot be determined")
                print("from these texts alone.")

    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()