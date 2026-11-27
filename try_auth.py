import httpx

BASE = "http://localhost:8000"
GOOD = {"username": "aigerim@example.com", "password": "aigerim-demo-pass"}

failed = 0


def check(title: str, ok: bool, note: str = "") -> None:
    global failed
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {title:<32} {note}")


r = httpx.post(BASE + "/auth/login", data=GOOD)
token = r.json().get("access_token", "")
check("login with correct password", r.status_code == 200 and r.json().get("token_type") == "bearer",
      str(r.status_code))

r = httpx.post(BASE + "/auth/login", data={**GOOD, "password": "wrong-password"})
check("login with wrong password", r.status_code == 401
      and r.headers.get("www-authenticate") == "Bearer", str(r.status_code))

r = httpx.post(BASE + "/auth/login", data={"username": "nobody@example.com", "password": "x"})
check("login with unknown e-mail", r.status_code == 401, str(r.status_code))

r = httpx.get(BASE + "/me")
check("/me without a token", r.status_code == 401, str(r.status_code))

r = httpx.get(BASE + "/me", headers={"Authorization": f"Bearer {token}"})
body = r.json()
check("/me with a valid token", r.status_code == 200 and body.get("email") == GOOD["username"]
      and "passwordHash" not in body, f"{r.status_code} {body}")

r = httpx.get(BASE + "/me", headers={"Authorization": "Bearer garbage"})
check("/me with a garbage token", r.status_code == 401, str(r.status_code))

print(f"{6 - failed} of 6 as expected")
