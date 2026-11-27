"""GraphQL scanner: probes every field anonymously and prints 'open' or the first error."""

import httpx

URL = "http://localhost:8000/graphql"

# Non-existent IDs ("nope", "0"): nothing is changed and nothing real is read.
# Nested fields need a parent object, so they are reached through an open root field.
PROBES = [
    ("Query.courses", "{ courses(limit: 1) { id } }"),
    ("Query.course", '{ course(id: "nope") { id } }'),
    ("Query.me", "{ me { id } }"),
    ("Query.students", "{ students(limit: 1) { id } }"),
    ("Query.student", '{ student(id: "0") { id } }'),
    ("Query.enrollments", "{ enrollments(limit: 1) { id } }"),
    ("Course.enrollments", "{ courses(limit: 1) { enrollments { id } } }"),
    ("Student.enrollments", "{ enrollments(limit: 1) { student { enrollments { id } } } }"),
    ("Student.email", "{ enrollments(limit: 1) { student { email } } }"),
    ("Mutation.enroll",
     'mutation { enroll(input: {courseId: "nope", studentId: "0"}) { userErrors { code } } }'),
    ("Mutation.likeCourse",
     'mutation { likeCourse(id: "nope") { userErrors { code } } }'),
]

open_count = 0
for name, query in PROBES:
    response = httpx.post(URL, json={"query": query})  # no Authorization header
    if response.headers.get("content-type", "").startswith("application/json"):
        errors = response.json().get("errors")
    else:
        errors = [{"message": f"HTTP {response.status_code}"}]
    if errors:
        result = errors[0]["message"]
    else:
        result = "open"
        open_count += 1
    print(f"{name:<22} {result}")
print(f"\n{open_count} of {len(PROBES)} fields are open for anonymous")
