from fastapi.testclient import TestClient


class TestUserRegistration:
    """Tests for POST /api/auth/register."""

    def test_register_user_success(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Alice Johnson",
                "email": "alice@example.com",
                "password": "StrongPassword123!",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "alice@example.com"
        assert data["full_name"] == "Alice Johnson"
        assert data["role"] == "user"
        assert "id" in data
        assert "password" not in data
        assert "hashed_password" not in data

    def test_register_duplicate_email_rejected(self, client: TestClient) -> None:
        payload = {
            "full_name": "Alice Johnson",
            "email": "alice@example.com",
            "password": "StrongPassword123!",
        }
        first = client.post("/api/auth/register", json=payload)
        assert first.status_code == 201

        duplicate = client.post("/api/auth/register", json=payload)
        assert duplicate.status_code == 409
        assert "already exists" in duplicate.json()["detail"].lower()

    def test_register_invalid_email_rejected(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Bad Email",
                "email": "not-an-email",
                "password": "StrongPassword123!",
            },
        )
        assert response.status_code == 422

    def test_register_short_password_rejected(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Short Pass",
                "email": "short@example.com",
                "password": "123",
            },
        )
        assert response.status_code == 422

    def test_register_cannot_escalate_role_to_admin(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/register",
            json={
                "full_name": "Sneaky User",
                "email": "sneaky@example.com",
                "password": "StrongPassword123!",
                "role": "admin",
            },
        )
        assert response.status_code == 201
        assert response.json()["role"] == "user"

    def test_register_password_exceeding_bcrypt_72_bytes_rejected_gracefully(
        self, client: TestClient
    ) -> None:
        ascii_long = client.post(
            "/api/auth/register",
            json={
                "full_name": "Long Pass",
                "email": "longpass@example.com",
                "password": "A" * 80,
            },
        )
        assert ascii_long.status_code == 422

        utf8_long = client.post(
            "/api/auth/register",
            json={
                "full_name": "Emoji Pass",
                "email": "emojipass@example.com",
                "password": "🔐" * 20,  # 20 chars, 80 UTF-8 bytes
            },
        )
        assert utf8_long.status_code == 422


class TestUserLoginAndProfile:
    """Tests for POST /api/auth/login and GET /api/auth/me."""

    def test_login_success_returns_jwt_and_user(self, client: TestClient) -> None:
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Bob Smith",
                "email": "bob@example.com",
                "password": "BobPassword123!",
            },
        )
        response = client.post(
            "/api/auth/login",
            json={
                "email": "bob@example.com",
                "password": "BobPassword123!",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["email"] == "bob@example.com"
        assert data["user"]["role"] == "user"

    def test_login_wrong_password_returns_401(self, client: TestClient) -> None:
        client.post(
            "/api/auth/register",
            json={
                "full_name": "Bob Smith",
                "email": "bob@example.com",
                "password": "BobPassword123!",
            },
        )
        response = client.post(
            "/api/auth/login",
            json={
                "email": "bob@example.com",
                "password": "WrongPassword!",
            },
        )
        assert response.status_code == 401
        assert "invalid" in response.json()["detail"].lower()

    def test_login_unknown_email_returns_401(self, client: TestClient) -> None:
        response = client.post(
            "/api/auth/login",
            json={
                "email": "nobody@example.com",
                "password": "SomePassword123!",
            },
        )
        assert response.status_code == 401

    def test_login_with_password_exceeding_72_bytes_returns_401_not_500(
        self, client: TestClient, regular_user
    ) -> None:
        response = client.post(
            "/api/auth/login",
            json={
                "email": regular_user.email,
                "password": "A" * 80,
            },
        )
        assert response.status_code == 401

    def test_get_me_authenticated(self, client: TestClient, user_headers: dict[str, str]) -> None:
        response = client.get("/api/auth/me", headers=user_headers)
        assert response.status_code == 200
        assert response.json()["email"] == "user@example.com"
        assert response.json()["role"] == "user"

    def test_get_me_unauthenticated_returns_401(self, client: TestClient) -> None:
        response = client.get("/api/auth/me")
        assert response.status_code == 401

    def test_get_me_invalid_token_returns_401(self, client: TestClient) -> None:
        response = client.get(
            "/api/auth/me",
            headers={"Authorization": "Bearer invalid.jwt.token"},
        )
        assert response.status_code == 401
