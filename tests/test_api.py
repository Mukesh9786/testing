import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    app.mongodb_available = False
    with TestClient(app) as test_client:
        yield test_client


def test_login_success(client):
    response = client.post("/api/auth/login", json={"username":"viewer","password":"viewer123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_login_failure(client):
    response = client.post("/api/auth/login", json={"username":"viewer","password":"wrong"})
    assert response.status_code == 401


def test_dashboard_requires_auth(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 401


def test_dashboard_and_chat(client):
    login = client.post("/api/auth/login", json={"username":"viewer","password":"viewer123"}).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    dashboard = client.get("/api/dashboard", headers=headers)
    chat = client.post("/api/chat", headers=headers, json={"message":"Check unit health"})
    assert dashboard.status_code == 200
    assert len(dashboard.json()["kpi_table"]) > 0
    assert chat.status_code == 200
