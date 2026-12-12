import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from src.app import app


client = TestClient(app)


def test_logged_out_users_can_view_activities():
    response = client.get("/activities")

    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_logged_out_users_cannot_modify_registrations():
    signup = client.post(
        "/activities/Chess Club/signup",
        params={"email": "student@mergington.edu"},
    )
    unregister = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "michael@mergington.edu"},
    )

    assert signup.status_code == 401
    assert unregister.status_code == 401


def test_teacher_can_login_and_modify_registrations():
    login = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin"},
    )
    assert login.status_code == 200

    status = client.get("/auth/status")
    assert status.status_code == 200
    assert status.json()["is_admin"] is True

    signup = client.post(
        "/activities/Chess Club/signup",
        params={"email": "newstudent@mergington.edu"},
    )
    assert signup.status_code == 200

    unregister = client.delete(
        "/activities/Chess Club/unregister",
        params={"email": "newstudent@mergington.edu"},
    )
    assert unregister.status_code == 200

    client.post("/auth/logout")
