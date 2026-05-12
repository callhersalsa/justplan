from cryptography.fernet import Fernet
import html

from app.config import get_settings

settings = get_settings()

# Reminder: Generate a real encryption key and store it securely in backend/.env
# Example: ENCRYPTION_KEY=$(python -c 'from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())')

def _get_cipher() -> Fernet:
    if not settings.encryption_key:
        raise ValueError("Encryption key not set. Please configure ENCRYPTION_KEY in backend/.env.")
    return Fernet(settings.encryption_key.encode())

def encrypt_data(data: str) -> str:
    cipher = _get_cipher()
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(token: str) -> str:
    cipher = _get_cipher()
    return cipher.decrypt(token.encode()).decode()

def sanitize_text(text: str) -> str:
    # Basic HTML escaping to prevent injection attacks when sending to external APIs
    return html.escape(text.strip())