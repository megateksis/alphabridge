from cryptography.fernet import Fernet
from app.config import settings
import base64

def get_encryption_key():
    if not settings.ENCRYPTION_KEY:
        raise ValueError("ENCRYPTION_KEY not set in environment")
    return settings.ENCRYPTION_KEY.encode()

def encrypt_password(password: str) -> str:
    key = get_encryption_key()
    fernet = Fernet(key)
    return fernet.encrypt(password.encode()).decode()

def decrypt_password(encrypted_password: str) -> str:
    key = get_encryption_key()
    fernet = Fernet(key)
    return fernet.decrypt(encrypted_password.encode()).decode()
