# CipherLab — Flask Web Application

This is the Flask web edition of the supplied CipherLab desktop project. The existing six classical cipher files, quiz modules, key-recovery service and tests are retained. The original algorithm files are not edited. The four additional files supplied separately are copied into `algorithms/` and called through a Flask adapter.

## Run on Windows (PowerShell)

```powershell
cd path\to\CipherLab_Flask
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

Alternatively, double-click `run_flask.bat`.

## Included

- Flask backend with JSON endpoints for encryption/decryption, key recovery and quiz practice.
- Responsive dark UI with dashboard, algorithm library, operation workspace, key recovery and student practice.
- Letter/pair/block-aware animation with play, pause/resume, replay and speed control.
- Ten algorithms: Caesar, Monoalphabetic, Playfair, Rail Fence, Hill 2×2, OTP, AES-256-GCM, RSA, Vigenère and Jefferson Disk.
- Original desktop GUI source remains in `gui/`; original algorithms remain in `algorithms/`.

## Important implementation notes

- The six original classical ciphers continue to run through `services/cipher_service.py` and their existing source files.
- The Vigenère `.py` and Jefferson `.ipynb` files contain interactive terminal menus. The Flask adapter loads only their imports, constants and function definitions, skipping those menus; their source files remain unchanged.
- AES-GCM is represented as an authenticated block/data operation, not fake per-letter substitution. Its Base64 output includes salt, nonce, tag and ciphertext.
- RSA uses the provided educational small-prime implementation. It is not production-grade RSA. Encrypting generates a demo keypair; retain the JSON key shown in the key field to decrypt.
- Jefferson requires its generated disk order and offset to decrypt; keep the JSON key returned after encryption.
- Existing Playfair/Hill implementations normalize letters and may add filler X; OTP removes spaces and uses uppercase A–Z, matching the original bridge behavior.
- The existing quiz generator remains focused on the six original ciphers. This avoids silently changing its question-generation rules.

## Tests

Run the original test suite from this folder:

```powershell
python -m unittest discover -s tests -v
```

The test suite includes SHA-256 checks that verify the original algorithm source files remain unchanged.
