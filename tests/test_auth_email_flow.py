"""
Contract/regression tests for the email-verification and password-reset flows.

Run with:  python -m unittest tests.test_auth_email_flow -v

Uses an in-memory SQLite database plus dependency overrides, so no running
server, real credentials, or outbound SMTP is required.
"""

import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.limiter import limiter
from app.db.session import get_db
from app.main import app
from app.models.base import Base
from app.models.token import EmailVerificationToken, PasswordResetToken
from app.models.user import User


class AuthEmailFlowTests(unittest.TestCase):
    def setUp(self):
        # Rate limits are process-wide; clear them so test cases are isolated.
        limiter.reset()

        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine, autocommit=False, autoflush=False)

        def override_get_db():
            db = self.Session()
            try:
                yield db
            finally:
                db.close()

        app.dependency_overrides[get_db] = override_get_db

        # Capture email side effects instead of talking to a real SMTP server.
        self.verification_patcher = patch("app.routers.auth.send_verification_email")
        self.reset_patcher = patch("app.routers.auth.send_password_reset_email")
        self.send_verification = self.verification_patcher.start()
        self.send_reset = self.reset_patcher.start()

        self.client = TestClient(app)

    def tearDown(self):
        self.verification_patcher.stop()
        self.reset_patcher.stop()
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    # -- helpers ---------------------------------------------------------
    def register(self, email, name="Test User", password="password123"):
        return self.client.post(
            "/api/auth/register",
            json={"name": name, "email": email, "password": password},
        )

    def login(self, email, password="password123"):
        return self.client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )

    def get_user(self, email):
        db = self.Session()
        try:
            return db.query(User).filter(
                func.lower(User.email) == email.strip().lower()
            ).first()
        finally:
            db.close()

    def verification_token(self, email):
        db = self.Session()
        try:
            user = self.get_user(email)
            row = (
                db.query(EmailVerificationToken)
                .filter(EmailVerificationToken.user_id == user.id)
                .first()
            )
            return row.token if row else None
        finally:
            db.close()

    def reset_token_row(self, email):
        db = self.Session()
        try:
            user = self.get_user(email)
            return (
                db.query(PasswordResetToken)
                .filter(PasswordResetToken.user_id == user.id)
                .first()
            )
        finally:
            db.close()

    # -- register / verify ----------------------------------------------
    def test_register_issues_verification_token_and_queues_email(self):
        resp = self.register("verify-flow@test.com")
        self.assertEqual(resp.status_code, 201)
        self.assertIn("check your email", resp.json()["message"].lower())
        self.assertIsNotNone(self.verification_token("verify-flow@test.com"))
        self.assertEqual(self.send_verification.call_count, 1)
        self.assertEqual(self.send_verification.call_args.args[0], "verify-flow@test.com")

    def test_verify_email_succeeds_then_allows_login(self):
        self.register("verify-ok@test.com")
        token = self.verification_token("verify-ok@test.com")

        # Unverified accounts cannot log in.
        self.assertEqual(self.login("verify-ok@test.com").status_code, 403)

        resp = self.client.post("/api/auth/verify-email", json={"token": token})
        self.assertEqual(resp.status_code, 200)
        self.assertIsNotNone(self.get_user("verify-ok@test.com").email_verified)
        self.assertIsNone(self.verification_token("verify-ok@test.com"))
        self.assertEqual(self.login("verify-ok@test.com").status_code, 200)

    def test_verify_email_rejects_used_or_unknown_token(self):
        self.register("verify-once@test.com")
        token = self.verification_token("verify-once@test.com")
        self.assertEqual(
            self.client.post("/api/auth/verify-email", json={"token": token}).status_code,
            200,
        )
        self.assertEqual(
            self.client.post("/api/auth/verify-email", json={"token": token}).status_code,
            400,
        )
        self.assertEqual(
            self.client.post(
                "/api/auth/verify-email", json={"token": "does-not-exist"}
            ).status_code,
            400,
        )

    def test_verify_email_requires_a_token(self):
        resp = self.client.post("/api/auth/verify-email", json={})
        self.assertEqual(resp.status_code, 422)

    # -- resend verification ---------------------------------------------
    def test_resend_rotation_and_enumeration_hiding(self):
        self.register("resend@test.com")
        old_token = self.verification_token("resend@test.com")

        resp = self.client.post(
            "/api/auth/resend-verification", json={"email": "resend@test.com"}
        )
        self.assertEqual(resp.status_code, 200)
        new_token = self.verification_token("resend@test.com")
        self.assertNotEqual(new_token, old_token)
        self.assertEqual(self.send_verification.call_count, 2)  # register + resend

        # Unknown and already-verified emails return the same generic message.
        unknown = self.client.post(
            "/api/auth/resend-verification", json={"email": "nobody@test.com"}
        )
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(unknown.json()["message"], resp.json()["message"])
        self.assertEqual(self.send_verification.call_count, 2)

        self.client.post("/api/auth/verify-email", json={"token": new_token})
        self.client.post(
            "/api/auth/resend-verification", json={"email": "resend@test.com"}
        )
        self.assertEqual(self.send_verification.call_count, 2)  # no mail after verify

    def test_resend_verification_rejects_malformed_email(self):
        resp = self.client.post(
            "/api/auth/resend-verification", json={"email": "not-an-email"}
        )
        self.assertEqual(resp.status_code, 422)

    # -- forgot / reset password -----------------------------------------
    def test_forgot_password_and_reset_round_trip(self):
        self.register("reset@test.com")
        self.client.post(
            "/api/auth/verify-email", json={"token": self.verification_token("reset@test.com")}
        )
        token_row = self.reset_token_row("reset@test.com")
        self.assertIsNone(token_row)  # no reset token until requested

        resp = self.client.post(
            "/api/auth/forgot-password", json={"email": "reset@test.com"}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.send_reset.call_count, 1)

        row = self.reset_token_row("reset@test.com")
        self.assertIsNotNone(row)
        # Only a digest is stored, never the raw token that was emailed.
        self.assertNotEqual(row.token, self.send_reset.call_args.args[2])
        self.assertIsNone(row.used_at)

        reset = self.client.post(
            "/api/auth/reset-password",
            json={"token": self.send_reset.call_args.args[2], "new_password": "brandNew123"},
        )
        self.assertEqual(reset.status_code, 200)
        self.assertEqual(self.login("reset@test.com", "brandNew123").status_code, 200)
        self.assertEqual(self.login("reset@test.com", "password123").status_code, 401)

        # Token is single-use.
        self.assertEqual(
            self.client.post(
                "/api/auth/reset-password",
                json={
                    "token": self.send_reset.call_args.args[2],
                    "new_password": "anotherNew123",
                },
            ).status_code,
            400,
        )

    def test_forgot_password_hides_unknown_email(self):
        known = self.client.post(
            "/api/auth/forgot-password", json={"email": "reset@test.com"}
        )
        unknown = self.client.post(
            "/api/auth/forgot-password", json={"email": "nobody@test.com"}
        )
        self.assertEqual(known.status_code, 200)
        self.assertEqual(unknown.status_code, 200)
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(self.send_reset.call_count, 0)

    # -- session cookies / refresh ---------------------------------------
    def test_login_cookies_refresh_and_me(self):
        self.register("session@test.com")
        self.client.post("/api/auth/verify-email", json={"token": self.verification_token("session@test.com")})

        self.assertEqual(
            self.client.get("/api/auth/me").status_code, 401
        )  # anonymous users are simply unauthorized
        self.assertEqual(self.login("session@test.com").status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)

        refreshed = self.client.post("/api/auth/refresh")
        self.assertEqual(refreshed.status_code, 200)
        self.assertEqual(self.client.get("/api/auth/me").status_code, 200)

    def test_login_email_lookup_is_case_and_whitespace_insensitive(self):
        email = "CaseLogin@Test.com"
        self.register(email)
        self.client.post(
            "/api/auth/verify-email", json={"token": self.verification_token(email)}
        )
        for attempt in (email, email.lower(), f"  {email}  "):
            resp = self.login(attempt)
            self.assertEqual(resp.status_code, 200, attempt)
            self.assertEqual(resp.json()["email"].lower(), email.lower())


if __name__ == "__main__":
    unittest.main()
