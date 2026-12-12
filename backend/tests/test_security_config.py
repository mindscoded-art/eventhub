from datetime import timedelta

import jwt
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker

from app.core.config import Settings, get_settings
from app.core.security import create_access_token
from app.db.base import Base
from app.main import create_app
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository


class TestJwtAndConfigSecurity:
    """Tests for JWT validation, secret enforcement, and configurable demo seeding."""

    def test_expired_jwt_token_rejected(
        self, client: TestClient, regular_user
    ) -> None:
        expired_token = create_access_token(
            subject=regular_user.id,
            expires_delta=timedelta(seconds=-10),
        )
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {expired_token}"},
        )
        assert resp.status_code == 401

    def test_tampered_jwt_signature_rejected(
        self, client: TestClient, regular_user
    ) -> None:
        tampered = jwt.encode(
            {"sub": str(regular_user.id)},
            "wrong-signing-key-completely-different-secret",
            algorithm="HS256",
        )
        resp = client.get(
            "/api/auth/me",
            headers={"Authorization": f"Bearer {tampered}"},
        )
        assert resp.status_code == 401

    def test_settings_requires_explicit_strong_secret_key(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("SECRET_KEY", raising=False)
        with pytest.raises(ValidationError):
            Settings(_env_file=None)

        monkeypatch.setenv("SECRET_KEY", "too-short")
        with pytest.raises(ValidationError):
            Settings(_env_file=None)

    def test_startup_initializes_tables_without_seeding_demo_admin_by_default(
        self, tmp_path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        db_file = tmp_path / "secure_startup.db"
        monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
        monkeypatch.setenv("SECRET_KEY", "unit-test-only-secret-key-minimum-32-bytes!")
        monkeypatch.delenv("SEED_DEMO_DATA", raising=False)
        isolated_settings = Settings(_env_file=None)
        assert isolated_settings.seed_demo_data is False
        monkeypatch.setattr("app.main.get_settings", lambda: isolated_settings)

        engine = create_engine(
            f"sqlite:///{db_file}",
            connect_args={"check_same_thread": False},
        )
        SessionTesting = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        app = create_app(db_engine=engine, session_factory=SessionTesting)
        with TestClient(app):
            pass

        inspector = inspect(engine)
        assert set(inspector.get_table_names()) >= {"users", "events", "bookings"}

        db = SessionTesting()
        try:
            assert UserRepository(db).get_by_email("admin@eventhub.com") is None
            assert EventRepository(db).list_events(include_past=True) == []
        finally:
            db.close()
            engine.dispose()
            get_settings.cache_clear()

    def test_startup_seeds_demo_data_only_when_explicitly_enabled(
        self, tmp_path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        db_file = tmp_path / "demo_startup.db"
        monkeypatch.setenv("DATABASE_URL", f"sqlite:///{db_file}")
        monkeypatch.setenv("SECRET_KEY", "unit-test-only-secret-key-minimum-32-bytes!")
        monkeypatch.setenv("SEED_DEMO_DATA", "true")
        demo_settings = Settings(_env_file=None)
        monkeypatch.setattr("app.main.get_settings", lambda: demo_settings)

        engine = create_engine(
            f"sqlite:///{db_file}",
            connect_args={"check_same_thread": False},
        )
        SessionTesting = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        app = create_app(db_engine=engine, session_factory=SessionTesting)
        with TestClient(app):
            pass

        db = SessionTesting()
        try:
            assert UserRepository(db).get_by_email("admin@eventhub.com") is not None
            assert len(EventRepository(db).list_events(include_past=True)) == 5
        finally:
            db.close()
            engine.dispose()
            get_settings.cache_clear()
