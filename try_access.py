"""Access matrix: 5 requests x 3 roles (14 checks; the admin has no own student)."""

import httpx
from sqlalchemy import text

from db import SessionLocal

BASE = "http://localhost:8000"
PASSWORDS = {
    "student": ("aigerim@example.com", "aigerim-demo-pass"),  # student_id = 1
    "admin": ("admin@example.com", "admin-demo-password"),
}


def token_for(role: str) -> str | None:
    if role == "anonymous":
        return None
    email, password = PASSWORDS[role]
    r = httpx.post(BASE + "/auth/login", data={"username": email, "password": password})
    r.raise_for_status()
    return r.json()["access_token"]


def clean_enrollments() -> None:
    with SessionLocal() as db:
        db.execute(text("DELETE FROM enrollments WHERE course_id = 'web-security'"))
        db.commit()


def enroll(student_id: int):
    return ("POST", "/enrollments", {"courseId": "web-security", "studentId": student_id})


# (title, request, {role: expected status}); a missing role is not checked
REQUESTS = [
    ("GET /me", ("GET", "/me", None),
     {"anonymous": 401, "student": 200, "admin": 200}),
    ("GET /enrollments", ("GET", "/enrollments", None),
     {"anonymous": 401, "student": 403, "admin": 200}),
    ("POST /enrollments (own, student 1)", enroll(1),
     {"anonymous": 401, "student": 201}),
    ("POST /enrollments (other, student 2)", enroll(2),
     {"anonymous": 401, "student": 403, "admin": 201}),
    ("GET /courses (open)", ("GET", "/courses", None),
     {"anonymous": 200, "student": 200, "admin": 200}),
]

tokens = {role: token_for(role) for role in ("anonymous", "student", "admin")}
failed = total = 0
print(f"{'request':<38} {'anonymous':<10} {'student':<10} {'admin':<10}")
for title, (method, path, body), expected in REQUESTS:
    cells = []
    for role in ("anonymous", "student", "admin"):
        if role not in expected:
            cells.append("-")
            continue
        clean_enrollments()  # every request starts from the same state
        headers = {"Authorization": f"Bearer {tokens[role]}"} if tokens[role] else {}
        r = httpx.request(method, BASE + path, json=body, headers=headers)
        ok = r.status_code == expected[role]
        total += 1
        failed += not ok
        cells.append(f"{r.status_code}{'' if ok else ' FAIL'}")
    print(f"{title:<38} " + " ".join(f"{c:<10}" for c in cells))
clean_enrollments()
print(f"{total - failed} of {total} as expected")
