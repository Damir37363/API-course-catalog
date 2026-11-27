"""REST scanner: calls every route of /openapi.json as anonymous, student and admin."""

import re

import httpx

BASE = "http://localhost:8000"
SKIP = {"/auth/login", "/graphql"}
METHODS = ("get", "post", "put", "patch", "delete")
ROLES = {
    "anonymous": None,
    "student": ("aigerim@example.com", "aigerim-demo-pass"),
    "admin": ("admin@example.com", "admin-demo-password"),
}


def token_for(credentials: tuple[str, str] | None) -> str | None:
    if credentials is None:
        return None
    email, password = credentials
    r = httpx.post(BASE + "/auth/login", data={"username": email, "password": password})
    r.raise_for_status()
    return r.json()["access_token"]


spec = httpx.get(BASE + "/openapi.json").json()
routes = [
    (method.upper(), path)
    for path, item in spec["paths"].items()
    if path not in SKIP
    for method in METHODS
    if method in item
]
tokens = {role: token_for(cred) for role, cred in ROLES.items()}

print(f"{'route':<40} {'anonymous':<10} {'student':<10} {'admin':<10}")
open_routes = []
for method, path in routes:
    url = BASE + re.sub(r"\{[^}]+\}", "0", path)  # every {param} becomes 0
    statuses = {}
    for role, token in tokens.items():
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        kwargs = {"json": {}} if method == "POST" else {}
        statuses[role] = httpx.request(method, url, headers=headers, **kwargs).status_code
    # 401/403 means the guard stopped us; anything else means the handler was reached
    if statuses["anonymous"] not in (401, 403):
        open_routes.append(f"{method} {path}")
    print(
        f"{method + ' ' + path:<40} "
        f"{statuses['anonymous']:<10} {statuses['student']:<10} {statuses['admin']:<10}"
    )

print(f"\nOpen for anonymous: {len(open_routes)} route(s)")
for route in open_routes:
    print(f"  {route}")
