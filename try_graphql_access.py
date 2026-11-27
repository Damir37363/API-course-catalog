import httpx

BASE = "http://localhost:8000"
URL = BASE + "/graphql"


def login(email: str, password: str) -> str:
    r = httpx.post(BASE + "/auth/login", data={"username": email, "password": password})
    r.raise_for_status()
    return r.json()["access_token"]


def gql(query: str, token: str | None = None) -> httpx.Response:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return httpx.post(URL, json={"query": query}, headers=headers)


student = login("aigerim@example.com", "aigerim-demo-pass")  # student_id = 1
admin = login("admin@example.com", "admin-demo-password")

ME = "{ me { email role } }"
STUDENTS = "{ students { name email } }"
NESTED = "{ enrollments(limit: 4) { student { email } } }"  # students 1, 1, 2, 2


def first_error(r: httpx.Response) -> str:
    errors = r.json().get("errors") or []
    return errors[0]["message"] if errors else "-"


def shown_hidden(r: httpx.Response) -> tuple[int, int]:
    emails = [e["student"]["email"] for e in r.json()["data"]["enrollments"]]
    return sum(e is not None for e in emails), sum(e is None for e in emails)


# (description, response, check(response) -> (ok, note))
CASES = [
    ("anonymous: me", gql(ME),
     lambda r: (first_error(r) == "Authentication required", first_error(r))),
    ("student: me", gql(ME, student),
     lambda r: (r.json()["data"]["me"]["email"] == "aigerim@example.com", str(r.json()["data"]["me"]))),
    ("admin: me", gql(ME, admin),
     lambda r: (r.json()["data"]["me"]["role"] == "admin", str(r.json()["data"]["me"]))),
    ("anonymous: students", gql(STUDENTS),
     lambda r: (first_error(r) == "Admin role required", first_error(r))),
    ("student: students", gql(STUDENTS, student),
     lambda r: (first_error(r) == "Admin role required", first_error(r))),
    ("admin: students (with e-mails)", gql(STUDENTS, admin),
     lambda r: (len(r.json()["data"]["students"]) == 3
                and all(s["email"] for s in r.json()["data"]["students"]),
                f"{len(r.json()['data']['students'])} students")),
    ("student: enrollments -> student.email", gql(NESTED, student),
     lambda r: (shown_hidden(r) == (2, 2), "{} shown, {} hidden".format(*shown_hidden(r)))),
    ("admin: enrollments -> student.email", gql(NESTED, admin),
     lambda r: (shown_hidden(r) == (4, 0), "{} shown, {} hidden".format(*shown_hidden(r)))),
    ("invalid token", gql(ME, "garbage"),
     lambda r: (r.status_code == 401, f"HTTP {r.status_code}")),
]

failed = 0
for title, response, check in CASES:
    ok, note = check(response)
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {title:<38} {note}")
print(f"{len(CASES) - failed} of {len(CASES)} as expected")
