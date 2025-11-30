# Aetherius Encryption Library

Standalone Fernet encryption utilities extracted from Aetherius v2.0.

## Installation

The library is part of Aetherius and requires the `cryptography` package:

```bash
pip install cryptography
```

## Quick Start

```python
from jarvis.encryption_lib import encrypt, decrypt, EncryptionManager

# Simple API (uses default key)
ciphertext = encrypt(b"secret data")
plaintext = decrypt(ciphertext)

# String helpers
from jarvis.encryption_lib import encrypt_string, decrypt_string
encrypted = encrypt_string("hello world")
text = decrypt_string(encrypted)
```

## EncryptionManager

For more control, use the `EncryptionManager` class:

```python
from jarvis.encryption_lib import EncryptionManager, generate_key

# Custom key
key = generate_key()
mgr = EncryptionManager(key=key)

# Encrypt/decrypt bytes
encrypted = mgr.encrypt(b"data")
decrypted = mgr.decrypt(encrypted)

# JSON support
obj = {"user": "alice", "score": 100}
encrypted = mgr.encrypt_json(obj)
restored = mgr.decrypt_json(encrypted)

# File encryption
mgr.encrypt_file(Path("secret.txt"))  # Creates secret.txt.enc
mgr.decrypt_file(Path("secret.txt.enc"), Path("restored.txt"))
```

## Key Management

Keys are stored at `$AETHERIUS_DATA_DIR/.master_key` (default: `data/.master_key`).

```python
from jarvis.encryption_lib import generate_key, load_key

# Generate new key
key = generate_key()  # 44-byte Fernet key

# Load existing key
key = load_key()  # Returns None if not found
```

## Key Rotation

The library auto-integrates with `key_manager` for rotation support. When `key_rotate()` is called,
the cached Fernet is automatically invalidated via a registered callback.

```python
from jarvis.classes.key_manager import key_rotate
from jarvis.encryption_lib import encrypt, decrypt

# Key rotation automatically refreshes encryption_lib cache
key_rotate()  # Callback clears cached Fernet

# Subsequent encrypt/decrypt use new key
ciphertext = encrypt(b"new data")
```

## Security Notes

- Keys are stored with 0o600 permissions (owner read/write only)
- Each encryption produces unique ciphertext (Fernet uses random IV)
- Invalid keys raise `cryptography.fernet.InvalidToken`
- Thread-safe via key_manager's RLock

## API Reference

| Function | Description |
|----------|-------------|
| `generate_key()` | Generate new Fernet key |
| `load_key(path)` | Load key from file |
| `encrypt(data)` | Encrypt bytes |
| `decrypt(data)` | Decrypt bytes |
| `encrypt_string(text)` | Encrypt UTF-8 string |
| `decrypt_string(data)` | Decrypt to UTF-8 string |

| EncryptionManager Method | Description |
|--------------------------|-------------|
| `encrypt(data)` | Encrypt bytes |
| `decrypt(data)` | Decrypt bytes |
| `encrypt_json(obj)` | Encrypt JSON object |
| `decrypt_json(data)` | Decrypt to JSON object |
| `encrypt_file(src, dst)` | Encrypt file |
| `decrypt_file(src, dst)` | Decrypt file |
