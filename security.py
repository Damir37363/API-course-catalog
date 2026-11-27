from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from config import settings

# Argon2id with the library's recommended parameters
password_hash = PasswordHash.recommended()

# Verified even when the e-mail does not exist: equal time for both cases
DUMMY_HASH = password_hash.hash("not-a-real-password")

ALGORITHM = "HS256"
ISSUER = "course-catalog-api"


def create_access_token(user_id: int) -> str:
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),  # the sub claim must be a string
        "iss": ISSUER,
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(claims, settings.secret_key, algorithm=ALGORITHM)


def read_access_token(token: str) -> int:
    claims = jwt.decode(
        token,
        settings.secret_key,
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        options={"require": ["exp", "sub", "iss"]},
    )
    try:
        return int(claims["sub"])
    except ValueError:
        raise jwt.InvalidTokenError("sub is not a user id") from None
