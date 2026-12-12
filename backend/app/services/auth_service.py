from app.core.exceptions import AuthenticationError, ConflictError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse


class AuthService:
    """Business logic for user registration and JWT authentication."""

    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    def register(self, payload: UserRegisterRequest) -> User:
        existing = self.user_repo.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError("A user with this email already exists")

        hashed = hash_password(payload.password)
        # Always assign the standard user role on self-registration
        return self.user_repo.create(
            full_name=payload.full_name,
            email=payload.email,
            hashed_password=hashed,
            role="user",
        )

    def login(self, payload: UserLoginRequest) -> TokenResponse:
        user = self.user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")

        token = create_access_token(
            subject=user.id,
            extra_claims={"role": user.role, "email": user.email},
        )
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
