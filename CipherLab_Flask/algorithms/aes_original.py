import base64
import os
import hashlib
from Crypto.Cipher import AES


def aes_encrypt(plaintext, password):
    """Encrypt text using AES-256."""

    # Generate a random salt
    salt = os.urandom(16)

    # Generate a 256-bit key from the password
    key = hashlib.pbkdf2_hmac(
        'sha256', password.encode(), salt, 200000, dklen=32
    )

    # Create AES cipher
    cipher = AES.new(key, AES.MODE_GCM)

    # Encrypt the plaintext
    ciphertext, tag = cipher.encrypt_and_digest(
        plaintext.encode()
    )

    # Combine salt, nonce, tag and ciphertext
    result = salt + cipher.nonce + tag + ciphertext

    return base64.b64encode(result).decode()


def aes_decrypt(encrypted_text, password):
    """Decrypt text using AES-256."""

    try:
        # Decode Base64 data
        data = base64.b64decode(encrypted_text)

        # Extract salt, nonce, tag and ciphertext
        salt = data[:16]
        nonce = data[16:32]
        tag = data[32:48]
        ciphertext = data[48:]

        # Generate the same key
        key = hashlib.pbkdf2_hmac(
            'sha256', password.encode(), salt, 200000, dklen=32
        )

        # Create AES cipher
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

        # Decrypt and verify the data
        plaintext = cipher.decrypt_and_verify(ciphertext, tag)

        return plaintext.decode()

    except Exception:
        return "Decryption failed! Wrong password or invalid data."


def main():
    print("=== Advanced Encryption Standard (AES) ===")
    print("Encrypts and decrypts text using AES-256.")

    print("\n1. Encrypt")
    print("2. Decrypt")

    choice = input("Choose an option (1 or 2): ").strip()

    if choice not in ("1", "2"):
        print("Invalid choice!")
        return

    text = input("Enter your text: ")
    password = input("Enter your password: ")

    if not password:
        print("Password cannot be empty.")
        return

    if choice == "1":
        result = aes_encrypt(text, password)
        print("Encrypted text:", result)

    else:
        result = aes_decrypt(text, password)
        print("Decrypted text:", result)


if __name__ == "__main__":
    main()
