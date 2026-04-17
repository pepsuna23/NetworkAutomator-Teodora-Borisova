import os
from cryptography.fernet import Fernet

SECRET_KEY_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "secret.key")

def get_or_generate_key():
    if not os.path.exists(SECRET_KEY_FILE):
        key = Fernet.generate_key()
        with open(SECRET_KEY_FILE, "wb") as f:
            f.write(key)
        return key
    else:
        with open(SECRET_KEY_FILE, "rb") as f:
            return f.read()

def encrypt_password(password: str) -> str:
    key = get_or_generate_key()
    f = Fernet(key)
    return f.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password: str) -> str:
    key = get_or_generate_key()
    f = Fernet(key)
    return f.decrypt(encrypted_password.encode()).decode()
