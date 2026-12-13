"""
Regression tests for the security and data-integrity fixes.

Run with:  python -m unittest discover -s tests -v

Uses an in-memory SQLite database and FastAPI dependency overrides, so no
running server, real credentials, or extra packages are required.
"""

import unittest
from datetime import datetime, timezone
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.limiter import limiter
from app.db.session import get_db
from app.main import app
from app.models.base import Base
from app.models.todo_item import TodoItem
from app.models.user import User


class RegressionTests(unittest.TestCase):
    def setUp(self):
        # Rate limits are process-wide; clear them so test cases are isolated.
        limiter.reset()
        # Do not send real emails from tests.
        self.email_patcher = patch("app.routers.auth.send_verification_email")
        self.email_patcher.start()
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
        self.client = TestClient(app)

    def tearDown(self):
        self.email_patcher.stop()
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(self.engine)
        self.engine.dispose()

    # -- helpers ---------------------------------------------------------
    def register(self, name, email, password="password123"):
        return self.client.post(
            "/api/auth/register",
            json={"name": name, "email": email, "password": password},
        )

    def login(self, email, password="password123"):
        return self.client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )

    def make_user(self, email, role="user"):
        self.register(email.split("@")[0], email)
        db = self.Session()
        user = db.query(User).filter(User.email == email).one()
        user.role = role
        # Login now requires a verified email; these tests are not about that
        # gate, so mark the fixture user as verified before logging in.
        user.email_verified = datetime.now(timezone.utc)
        db.commit()
        user_id = user.id
        db.close()
        self.login(email)  # authenticate as the newly created user
        return user_id

    # -- critical bugs ---------------------------------------------------
    def test_restore_list_and_item_do_not_500(self):
        user_id = self.make_user("restore@test.com", "super_admin")
        self.login("restore@test.com")
        todo_list = self.client.post("/api/lists", json={"name": "My List"}).json()
        item = self.client.post(
            f"/api/lists/{todo_list['id']}/items", json={"text": "My Item"}
        ).json()
        self.client.delete(f"/api/lists/{todo_list['id']}")

        r = self.client.post(f"/api/admin/recovery/lists/{todo_list['id']}/restore")
        self.assertEqual(r.status_code, 200)
        self.assertIn("My List", r.json()["message"])

        r = self.client.post(f"/api/admin/recovery/items/{item['id']}/restore")
        self.assertEqual(r.status_code, 200)
        self.assertIn("My Item", r.json()["message"])

    def test_update_item_from_other_list_does_not_mutate(self):
        self.make_user("owner@test.com")
        list_a = self.client.post("/api/lists", json={"name": "A"}).json()
        self.client.post("/api/lists", json={"name": "B"})
        list_b = self.client.post("/api/lists", json={"name": "C"}).json()

        # Create an item in list B while "in" list B context is irrelevant —
        # the item is created under list_b, then targeted via list_a.
        item_b = self.client.post(
            f"/api/lists/{list_b['id']}/items", json={"text": "original"}
        ).json()

        r = self.client.put(
            f"/api/lists/{list_a['id']}/items/{item_b['id']}",
            json={"text": "tampered"},
        )
        self.assertEqual(r.status_code, 404)
        db = self.Session()
        self.assertEqual(
            db.query(TodoItem).filter(TodoItem.id == item_b['id']).one().text,
            "original",
        )
        db.close()

    def test_explicit_position_zero_is_honored(self):
        self.make_user("pos@test.com")
        todo_list = self.client.post("/api/lists", json={"name": "L"}).json()
        r = self.client.post(
            f"/api/lists/{todo_list['id']}/items",
            json={"text": "zero", "position": 0},
        )
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.json()["position"], 0)

    def test_partial_reorder_rejected(self):
        self.make_user("reorder@test.com")
        todo_list = self.client.post("/api/lists", json={"name": "L"}).json()
        ids = [
            self.client.post(
                f"/api/lists/{todo_list['id']}/items", json={"text": f"i{n}"}
            ).json()["id"]
            for n in range(3)
        ]
        r = self.client.post(
            f"/api/lists/{todo_list['id']}/items/reorder",
            json={"item_ids": ids[:-1]},
        )
        self.assertEqual(r.status_code, 404)
        r = self.client.post(
            f"/api/lists/{todo_list['id']}/items/reorder", json={"item_ids": ids}
        )
        self.assertEqual(r.status_code, 200)

    # -- high-risk security ---------------------------------------------
    def test_access_token_not_in_login_body(self):
        self.make_user("body@test.com")
        r = self.login("body@test.com")
        self.assertNotIn("access_token", r.json())

    def test_refresh_rejected_after_password_change(self):
        self.make_user("pw@test.com")
        self.login("pw@test.com")
        self.client.post(
            "/api/auth/change-password",
            json={"current_password": "password123", "new_password": "newpassword123"},
        )
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_logout_revokes_sessions(self):
        self.make_user("logout@test.com")
        self.login("logout@test.com")
        self.assertEqual(self.client.post("/api/auth/logout").status_code, 200)
        self.assertEqual(self.client.post("/api/auth/refresh").status_code, 401)

    def test_registration_cannot_take_over_deleted_account(self):
        self.make_user("deleted@test.com", "super_admin")
        target_id = self.make_user("admin@test.com", "admin")
        self.login("deleted@test.com")
        self.assertEqual(
            self.client.delete(f"/api/admin/users/{target_id}").status_code, 200
        )
        r = self.register("Attacker", "admin@test.com", "attackerpass")
        self.assertEqual(r.status_code, 400)

    def test_admin_cannot_ban_super_admin(self):
        super_id = self.make_user("super@test.com", "super_admin")
        self.make_user("regular_admin@test.com", "admin")
        self.login("regular_admin@test.com")
        r = self.client.post(f"/api/admin/users/{super_id}/ban")
        self.assertEqual(r.status_code, 403)

    def test_inactive_user_blocked_on_item_routes(self):
        user_id = self.make_user("inactive@test.com")
        db = self.Session()
        user = db.query(User).filter(User.id == user_id).one()
        user.status = "inactive"
        db.commit()
        db.close()
        self.login("inactive@test.com")
        r = self.client.post("/api/lists", json={"name": "L"})
        self.assertEqual(r.status_code, 403)

    def test_config_put_is_not_silently_accepted(self):
        self.make_user("cfg@test.com", "super_admin")
        self.login("cfg@test.com")
        r = self.client.put("/api/admin/config", json={"maintenance_mode": True})
        self.assertEqual(r.status_code, 501)


if __name__ == "__main__":
    unittest.main()
