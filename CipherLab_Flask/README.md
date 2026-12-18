# 🛡 CipherLab – Encryption Learning & Practice Platform

A desktop GUI (Python + CustomTkinter) for Information Security students to **encrypt, decrypt,
recover keys and practise** six ciphers. All cryptographic work is done by **your original files**
in `algorithms/`, which are never modified.

| Algorithm | Original file | Key |
|---|---|---|
| Caesar | `caeser.py` | integer shift |
| Monoalphabetic | `monoalphabetic.py` | 26-letter alphabet |
| Playfair | `playfair.py` | keyword |
| Rail Fence | `rail_fence.py` | number of rails |
| Hill 2×2 | `hill_cipher_single.py` (+ `hill_key.txt`) | 4 numbers / 4 letters |
| One-Time Pad | `One-time-pad.ipynb` | random letters, same length |

## Install & run (Windows)

1. Install **Python 3.9+** from python.org (tick *“Add Python to PATH”*; keep *tcl/tk* selected).
2. Open a terminal in the `CipherLab` folder and run:
   ```
   pip install -r requirements.txt
   python main.py
   ```
   or double-click **`run_cipherlab.bat`** after step 2's `pip install`.

Only one dependency is needed: `customtkinter` (tkinter ships with Python).

## Features

- **Dashboard** with quick access and algorithm cards
- **Encrypt / Decrypt** pages with validation, 🎲 random key, 📂 `hill_key.txt` loader and **Copy Result**
- **Key Recovery** (known plaintext + ciphertext) – always re-verified with your encryption function
- **Student Practice** quiz: random algorithm / word / valid key, Easy-Medium-Hard, score, correct/incorrect
  counters, progress bar, optional countdown timer, final results and feedback
- **Algorithms Library** with live examples computed by your code, and an **About** page

## How your original code is used (unmodified)

- `.py` files are imported directly (`from algorithms import caeser, ...`).
- `One-time-pad.ipynb` cannot be imported, and its code cell contains an interactive `while True`
  menu. `services/otp_loader.py` reads the notebook and executes **only its import and `def` blocks**
  (your code, unchanged), skipping the menu loop.
- `services/cipher_service.py` is the only bridge: it validates input, converts the key typed in the GUI
  into the format your functions expect, calls them, and reports the results.
- Your files' `main()` / `input()` menus are not used by the GUI. `hill_cipher_single.parse_key_input`
  calls `input()`, so the GUI uses its own key parser (`utils/validation.py`).

## Key recovery notes

| Algorithm | Result |
|---|---|
| Caesar, Hill, OTP | Key recovered with your `find_*` functions and verified |
| Rail Fence | Your `find_rail_fence_key`; all rail counts that fit are listed if several do |
| Monoalphabetic | Your `find_mono_key`: only letters that appear are known → shown as *partial / not unique*, plus one verified example completion |
| Playfair | **Not available**: your file has no recovery function and no direct formula exists (many squares fit the same pair). The GUI explains this instead of faking a key |

## Quiz rules

The correct answer is never stored: after you submit, your original `*_encrypt` function computes it.
Case and spaces are ignored when comparing. Hill and Playfair outputs include their filler `X`
(and Playfair treats J as I) exactly as your implementation produces them.

## Tests

```
python -m unittest discover -s tests -v
```
Includes a SHA-256 check (`tests/original_checksums.json`) proving your originals are unchanged.

## Project layout

```
main.py                  app window + navigation
algorithms/              YOUR ORIGINAL FILES (unchanged) + __init__.py
services/                cipher_service.py (bridge), otp_loader.py (notebook loader)
gui/                     pages + components + theme
quiz/                    question_generator.py, quiz_manager.py, scoring.py
utils/                   validation.py, helpers.py
tests/                   unit tests + original-file checksums
```
