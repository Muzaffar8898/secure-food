
import os
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

ALGORITHM = "HS256"
ISSUER = "secure-food-api"
AUDIENCE = "secure-food-clients"

def get_secret():
    secret = os.getenv("JWT_SECRET")

    if not secret or len(secret) < 32:
        raise RuntimeError(
            "JWT_SECRET must contain at least 32 characters"
        )

    return secret

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(
    password: str,
    stored_hash: str
) -> bool:
    return password_hash.verify(password, stored_hash)

def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iss": ISSUER,
        "aud": AUDIENCE,
        "iat": now,
        "exp": now + timedelta(minutes=15)
    }

    return jwt.encode(
        payload,
        get_secret(),
        algorithm=ALGORITHM
    )

def decode_access_token(token: str):
    return jwt.decode(
        token,
        get_secret(),
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE,
        options={"require": ["exp", "sub", "iat", "iss", "aud"]}
    )
