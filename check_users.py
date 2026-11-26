from sqlalchemy import select

from db import SessionLocal
from models import User
from security import password_hash
from seed_users import DEMO_USERS

with SessionLocal() as db:
    users = {u.email: u for u in db.scalars(select(User))}

ok = len(users) == 4
print(f"users: {len(users)} (expected 4) {'OK' if ok else 'FAIL'}")
for email, role, student_id, password in DEMO_USERS:
    u = users.get(email)
    checks = {
        "exists": u is not None,
        "argon2id": bool(u) and u.password_hash.startswith("$argon2id$"),
        "role": bool(u) and u.role == role,
        "student_id": bool(u) and u.student_id == student_id,
        "password": bool(u) and password_hash.verify(password, u.password_hash),
    }
    bad = [k for k, v in checks.items() if not v]
    ok &= not bad
    print(f"{email:22} {role:8} student_id={student_id}  {'OK' if not bad else 'FAIL: ' + ', '.join(bad)}")
print("ALL OK" if ok else "SOME CHECKS FAILED")
