"""
Security utilities: JWT generation, verification, and hashing
"""
import hashlib
import hmac
import time
from typing import Optional, Dict
import jwt
from app.core.config import settings

def hash_password(password: str) -> str:
    """Deterministic salted SHA-256 hash for secure local hashing."""
    salt = settings.SECRET_KEY[:16]
    return hashlib.sha256(f"{salt}{password}".encode("utf-8")).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return hmac.compare_digest(hash_password(plain_password), hashed_password)

def create_access_token(data: Dict, expires_delta_seconds: Optional[int] = None) -> str:
    to_encode = data.copy()
    expire_time = time.time() + (expires_delta_seconds or (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60))
    to_encode.update({"exp": int(expire_time)})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[Dict]:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except Exception:
        return None
