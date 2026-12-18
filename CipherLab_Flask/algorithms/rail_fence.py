# Rail Fence Cipher Algorithm

def rail_fence_encrypt(text, rails):
    text = "".join(text.split())

    if rails <= 1 or rails >= len(text):
        return text

    fence = [[] for _ in range(rails)]
    row = 0
    direction = 1

    for char in text:
        fence[row].append(char)
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction

    return "".join("".join(r) for r in fence)


def rail_fence_decrypt(text, rails):
    text = "".join(text.split())
    
    if rails <= 1 or rails >= len(text):
        return text

    pattern = []
    row = 0
    direction = 1

    for _ in text:
        pattern.append(row)
        if row == 0:
            direction = 1
        elif row == rails - 1:
            direction = -1
        row += direction

    counts = [pattern.count(r) for r in range(rails)]
    rail_chars = []
    index = 0
    for count in counts:
        rail_chars.append(list(text[index:index + count]))
        index += count

    positions = [0] * rails
    result = []
    for rail in pattern:
        result.append(rail_chars[rail][positions[rail]])
        positions[rail] += 1

    return "".join(result)


def find_rail_fence_key(plain_text, encrypted_text):
    plain_text ="".join(plain_text.split())
    encrypted_text = "".join(encrypted_text.split())
    if len(plain_text) != len(encrypted_text) or not plain_text:
        return None

    for rails in range(2, len(plain_text)):
        if rail_fence_encrypt(plain_text, rails) == encrypted_text:
            return rails

    if plain_text == encrypted_text:
        return 1

    return None


def main():
    print("=== Rail Fence Cipher ===")
    print("Rail Fence Cipher is a transposition cipher")
    print("that arranges characters in a zigzag pattern across rails.")

    print("\n1. Encrypt")
    print("2. Decrypt")
    print("3. Find Rails Key")

    choice = input("Choose an option: ")

    if choice == "1":
        text = input("Enter your text: ")
        rails = int(input("Enter number of rails: "))
        result = rail_fence_encrypt(text, rails)
        print("Encrypted text:", result)

    elif choice == "2":
        text = input("Enter your text: ")
        rails = int(input("Enter number of rails: "))
        result = rail_fence_decrypt(text, rails)
        print("Decrypted text:", result)

    elif choice == "3":
        plain_text = input("Enter original text: ")
        encrypted_text = input("Enter encrypted text: ")

        key = find_rail_fence_key(plain_text, encrypted_text)

        if key is not None:
            if rail_fence_encrypt(plain_text, key) == encrypted_text:
                print("Rails Key:", key)
            else:
                print("The texts do not match.")
        else:
            print("Cannot determine the key (texts do not match with any rail count).")

    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
