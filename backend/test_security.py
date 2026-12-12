from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    generate_refresh_token,
    hash_refresh_token
)


def test_security():

    password = "Temporary-Test-Password!2026"

    password_hash = hash_password(password)

    print("PASSWORD HASHING TEST")

    print(
        "Argon2id:",
        password_hash.startswith("$argon2id$")
    )

    print(
        "Valid password:",
        verify_password(password, password_hash)
    )

    print(
        "Invalid password:",
        verify_password(
            "WrongPassword",
            password_hash
        )
    )

    print("-" * 40)

    print("JWT TOKEN TEST")

    access_token = create_access_token(
        user_id=1,
        session_id="test-session"
    )

    payload = decode_access_token(access_token)

    print("Token validation successful")

    print("User ID:", payload["sub"])

    print("Token type:", payload["type"])

    print("-" * 40)

    print("REFRESH TOKEN TEST")

    refresh_token = generate_refresh_token()

    refresh_hash = hash_refresh_token(
        refresh_token
    )

    print(
        "Refresh token generated:",
        bool(refresh_token)
    )

    print(
        "Refresh token hash length:",
        len(refresh_hash)
    )


if __name__ == "__main__":

    test_security()