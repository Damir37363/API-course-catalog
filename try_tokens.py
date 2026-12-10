from datetime import datetime, timedelta, timezone

import httpx
import jwt

from config import settings
from security import ALGORITHM, ISSUER, create_access_token

BASE = "http://localhost:8000"
KEY = settings.secret_key
now = datetime.now(timezone.utc)


def claims(**changes):
    base = {"sub": "2", "ver": 0, "iss": ISSUER, "iat": now, "exp": now + timedelta(minutes=15)}
    base.update(changes)
    return {k: v for k, v in base.items() if v is not None}


def none_alg_token() -> str:
    return jwt.encode(claims(), None, algorithm="none")


# (description, token, expected status)
CASES = [
    ("valid token", create_access_token(2, 0), 200),
    ("expired token", jwt.encode(claims(exp=now - timedelta(minutes=1)), KEY, ALGORITHM), 401),
    ("signed with another key", jwt.encode(claims(), "x" * 32, ALGORITHM), 401),
    ("alg = none", none_alg_token(), 401),
    ("wrong issuer", jwt.encode(claims(iss="someone-else"), KEY, ALGORITHM), 401),
    ("no exp claim", jwt.encode(claims(exp=None), KEY, ALGORITHM), 401),
    ("sub is an integer", jwt.encode(claims(sub=2), KEY, ALGORITHM), 401),
    ("sub is not a number", jwt.encode(claims(sub="admin"), KEY, ALGORITHM), 401),
    ("user does not exist", jwt.encode(claims(sub="99999"), KEY, ALGORITHM), 401),
]

failed = 0
for title, token, status in CASES:
    r = httpx.get(BASE + "/me", headers={"Authorization": f"Bearer {token}"})
    detail = r.json().get("detail", "-") if r.status_code != 200 else "-"
    ok = r.status_code == status
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {title:<26} {r.status_code}  {detail}")
print(f"{len(CASES) - failed} of {len(CASES)} as expected")
