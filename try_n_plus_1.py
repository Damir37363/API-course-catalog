import httpx

BASE = "http://localhost:8000"
URL = BASE + "/graphql"

# Query.students is admin-only now: log in as the admin
login = httpx.post(
    BASE + "/auth/login",
    data={"username": "admin@example.com", "password": "admin-demo-password"},
)
login.raise_for_status()
HEADERS = {"Authorization": f"Bearer {login.json()['access_token']}"}

QUERIES = [
    (
        "students → enrollments → course",
        "{ students { name enrollments { course { title } } } }",
    ),
    (
        "enrollments → course, student",
        "{ enrollments { id course { title } student { name } } }",
    ),
]

# SQL queries = 1 (db.get(User, id) for the token) + the data queries
for title, query in QUERIES:
    response = httpx.post(URL, json={"query": query}, headers=HEADERS)
    response.raise_for_status()
    rows = len(next(iter(response.json()["data"].values())))
    queries = response.headers["x-sql-queries"]
    print(f"{title:<34} rows: {rows:<3} SQL queries: {queries}")
