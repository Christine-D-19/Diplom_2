USER_VALID_TEMPLATE = {
    "email": "replace_me@example.com",
    "password": "replace_me",
    "name": "replace_me",
}

USER_MISSING_FIELD_CASES = [
    ("email", {"password": "Password123", "name": "Test User"}),
    ("password", {"email": "test@example.com", "name": "Test User"}),
    ("name", {"email": "test@example.com", "password": "Password123"}),
]
