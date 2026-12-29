"""AES-256-GCM. The owner's id is bound in, so a blob can't be moved to another user."""
import base64, json, os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def _key():
    key = base64.urlsafe_b64decode(os.environ["DATA_KEY"])
    if len(key) != 32:
        raise ValueError("DATA_KEY must be 32 bytes")
    return AESGCM(key)

def encrypt(data, owner):
    nonce = os.urandom(12)
    return nonce + _key().encrypt(nonce, json.dumps(data).encode(), str(owner).encode())

def decrypt(blob, owner):
    blob = bytes(blob)
    return json.loads(_key().decrypt(blob[:12], blob[12:], str(owner).encode()))
