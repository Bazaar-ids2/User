import secrets
import hashlib
from datetime import datetime, timedelta, UTC

def generate_reset_token():
    return secrets.token_urlsafe(32)

def hash_token(token: str):
    return hashlib.sha256(token.encode()).hexdigest()

def build_reset_link(token: str):
    return f"https://tu-frontend.com/reset-password?token={token}"

def get_expiration():
    return datetime.now(UTC) + timedelta(hours=1)