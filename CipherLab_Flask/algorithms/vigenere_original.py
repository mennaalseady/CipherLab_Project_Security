
def encrypt(plaintext, key):
    ciphertext = ""
    key = key.upper()
    j = 0

    for char in plaintext:
        if char.isalpha():
            shift = ord(key[j % len(key)]) - ord('A')

            new_char = chr(
                (ord(char.upper()) - ord('A') + shift) % 26 + ord('A')
            )

            ciphertext += new_char
            j += 1
        else:
            ciphertext += char

    return ciphertext


def decrypt(ciphertext, key):
    plaintext = ""
    key = key.upper()
    j = 0

    for char in ciphertext:
        if char.isalpha():
            shift = ord(key[j % len(key)]) - ord('A')

            new_char = chr(
                (ord(char.upper()) - ord('A') - shift) % 26 + ord('A')
            )

            plaintext += new_char
            j += 1
        else:
            plaintext += char

    return plaintext



def find_key(plaintext, ciphertext):
    key = ""

    for p, c in zip(plaintext, ciphertext):
        if p.isalpha() and c.isalpha():
            shift = (ord(c.upper()) - ord(p.upper())) % 26
            key += chr(shift + ord('A'))

    for i in range(1, len(key)):
        if key[:i] == key[i:2*i]:
            return key[:i]

    return key



print("1- Encryption")
print("2- Decryption")
print("3- Find Key")

choice = int(input("Enter your choice: "))

if choice == 1:
    plaintext = input("Enter Plaintext: ")
    key = input("Enter Key: ")
    print("Encrypted Text:", encrypt(plaintext, key))

elif choice == 2:
    ciphertext = input("Enter Ciphertext: ")
    key = input("Enter Key: ")
    print("Decrypted Text:", decrypt(ciphertext, key))

elif choice == 3:
    plaintext = input("Enter Plaintext: ")
    ciphertext = input("Enter Ciphertext: ")
    print("Key:", find_key(plaintext, ciphertext))

else:
    print("Invalid Choice")
