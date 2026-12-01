from datetime import timedelta

import pytest
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from app import Order, User, create_app, db


@pytest.fixture
def api(tmp_path):
    app = create_app({
        "TESTING": True,
        "FORCE_HTTPS": False,
        "JWT_SECRET_KEY": "test-secret-with-more-than-thirty-two-bytes",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
        "RATELIMIT_STORAGE_URI": "memory://",
    })
    with app.app_context():
        db.create_all()
        db.session.add_all([
            User(email="an@example.com", password_hash=generate_password_hash("correct-password")),
            User(email="binh@example.com", password_hash=generate_password_hash("correct-password")),
        ])
        db.session.commit()
        db.session.add(Order(owner_id=2, item="private", quantity=1))
        db.session.commit()
    return app.test_client(), app


def login(client):
    response = client.post("/auth/login", json={"email": "an@example.com", "password": "correct-password"})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json["access_token"]}


def test_four_protections_and_crud(api):
    client, app = api
    assert client.post("/api/orders", json={"item": "book", "quantity": 1}).status_code == 401
    assert client.post("/auth/login", json={"email": "an@example.com", "password": "wrong"}).status_code == 401
    headers = login(client)
    assert client.post("/api/orders", headers=headers, json={"item": "", "quantity": 1}).status_code == 400
    assert client.post("/api/orders", headers=headers, json={"item": "book", "quantity": 1, "owner_id": 2}).status_code == 400
    created = client.post("/api/orders", headers=headers, json={"item": "book", "quantity": 1})
    assert created.status_code == 201
    assert created.json["owner_id"] == 1
    assert created.headers["X-Content-Type-Options"] == "nosniff"
    assert created.headers["Cache-Control"] == "no-store"
    assert client.get("/api/orders/1", headers=headers).status_code == 403
    order_id = created.json["id"]
    assert client.patch(f"/api/orders/{order_id}", headers=headers, json={"quantity": 2}).json["quantity"] == 2
    assert client.get("/api/orders", headers=headers).json["orders"][0]["quantity"] == 2
    for _ in range(7):
        assert client.post("/api/orders", headers=headers, json={"item": "book", "quantity": 1}).status_code == 201
    assert client.post("/api/orders", headers=headers, json={"item": "book", "quantity": 1}).status_code == 429
    with app.app_context():
        expired = create_access_token(identity="1", expires_delta=timedelta(seconds=-1))
    assert client.get("/api/orders", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_health_metrics_and_private_scrape(api):
    client, app = api
    assert client.get("/healthz").status_code == 200
    assert client.get("/livez").status_code == 200
    assert client.get("/readyz").status_code == 200
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert b"flask_http_request_total" in metrics.data
    assert client.get("/metrics", environ_base={"REMOTE_ADDR": "8.8.8.8"}).status_code == 403


def test_login_limited_by_ip_and_secret_required(api):
    client, app = api
    for _ in range(5):
        assert client.post("/auth/login", json={"email": "an@example.com", "password": "wrong"}).status_code == 401
    assert client.post("/auth/login", json={"email": "binh@example.com", "password": "wrong"}).status_code == 429
    with pytest.raises(RuntimeError, match="JWT_SECRET"):
        create_app({"JWT_SECRET_KEY": "weak"})
