import statistics
import time

import httpx

BASE = "http://localhost:8000"
ROUNDS = 40
USERS = {
    "nobody@example.com": "unknown e-mail",
    "aigerim@example.com": "known e-mail",
}

times: dict[str, list[float]] = {email: [] for email in USERS}
with httpx.Client(base_url=BASE) as client:
    for i in range(ROUNDS):
        email = list(USERS)[i % 2]  # alternate, so drift hits both groups equally
        start = time.perf_counter()
        client.post("/auth/login", data={"username": email, "password": "wrong-password"})
        times[email].append((time.perf_counter() - start) * 1000)

for email, label in USERS.items():
    values = times[email]
    print(f"{label:<14} n={len(values)}  median={statistics.median(values):7.1f} ms  "
          f"min={min(values):7.1f}  max={max(values):7.1f}")
ratio = statistics.median(times["nobody@example.com"]) / statistics.median(times["aigerim@example.com"])
print(f"unknown / known = {ratio:.2f} (close to 1.00 means no timing leak)")
