from cryptography.hazmat.primitives import hashes, serialization, padding
from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64, os

# Путь к ключам берём из переменной окружения, по умолчанию — ./keys
KEYS_DIR = os.environ.get("KEYS_DIR", os.path.join(os.path.dirname(__file__), "..", "keys"))

def ensure_keys():
    """Генерирует RSA-ключи, если их нет."""
    os.makedirs(KEYS_DIR, exist_ok=True)
    priv_path = os.path.join(KEYS_DIR, "private.pem")
    pub_path = os.path.join(KEYS_DIR, "public.pem")
    if not os.path.exists(priv_path):
        private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        with open(priv_path, "wb") as f:
            f.write(private_key.private_bytes(
                serialization.Encoding.PEM,
                serialization.PrivateFormat.PKCS8,
                serialization.NoEncryption()))
        with open(pub_path, "wb") as f:
            f.write(private_key.public_key().public_bytes(
                serialization.Encoding.PEM,
                serialization.PublicFormat.SubjectPublicKeyInfo))

def _load_private():
    ensure_keys()
    with open(os.path.join(KEYS_DIR, "private.pem"), "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None)

def _load_public():
    ensure_keys()
    with open(os.path.join(KEYS_DIR, "public.pem"), "rb") as f:
        return serialization.load_pem_public_key(f.read())

def _generate_aes_key():
    return os.urandom(32)

def encrypt_message(message: str) -> dict:
    aes_key = _generate_aes_key()
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
    encryptor = cipher.encryptor()
    padder = padding.PKCS7(128).padder()
    padded_data = padder.update(message.encode()) + padder.finalize()
    encrypted = encryptor.update(padded_data) + encryptor.finalize()
    return {
        "encrypted": base64.b64encode(encrypted).decode(),
        "iv": base64.b64encode(iv).decode(),
        "key": base64.b64encode(aes_key).decode()
    }

def decrypt_message(encrypted_b64: str, iv_b64: str, key_b64: str) -> str:
    encrypted = base64.b64decode(encrypted_b64)
    iv = base64.b64decode(iv_b64)
    aes_key = base64.b64decode(key_b64)
    cipher = Cipher(algorithms.AES(aes_key), modes.CBC(iv))
    decryptor = cipher.decryptor()
    padded_data = decryptor.update(encrypted) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    data = unpadder.update(padded_data) + unpadder.finalize()
    return data.decode()

def sign_message(message: str) -> str:
    key = _load_private()
    signature = key.sign(message.encode(), asym_padding.PKCS1v15(), hashes.SHA256())
    return base64.b64encode(signature).decode()

def verify_message(message: str, signature_b64: str) -> bool:
    try:
        key = _load_public()
        signature = base64.b64decode(signature_b64)
        key.verify(signature, message.encode(), asym_padding.PKCS1v15(), hashes.SHA256())
        return True
    except Exception:
        return False

def encrypt_and_sign(message: str) -> dict:
    encrypted_data = encrypt_message(message)
    signature = sign_message(message)
    return {**encrypted_data, "signature": signature}

def decrypt_and_verify(encrypted_b64: str, iv_b64: str, key_b64: str, signature_b64: str) -> dict:
    decrypted = decrypt_message(encrypted_b64, iv_b64, key_b64)
    is_valid = verify_message(decrypted, signature_b64)
    return {"message": decrypted, "valid": is_valid}