"""Buoi 10: Orders API, based on the JWT/ownership CRUD lab in Tuan_6."""

import ipaddress
import json
import logging
import os
import sys
import time
from uuid import uuid4

import click
from flask import Flask, g, jsonify, request
from flask_jwt_extended import JWTManager, get_jwt_identity, jwt_required, create_access_token
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy
from flask_talisman import Talisman
from prometheus_flask_exporter import PrometheusMetrics
from sqlalchemy import text
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.middleware.proxy_fix import ProxyFix


db = SQLAlchemy()
jwt = JWTManager()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(254), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    item = db.Column(db.String(200), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)

    def as_dict(self):
        return {"id": self.id, "owner_id": self.owner_id,
                "item": self.item, "quantity": self.quantity}


def create_app(config=None):
    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL", "sqlite:///week10.db"),
        JWT_SECRET_KEY=os.getenv("JWT_SECRET", ""),
        RATELIMIT_STORAGE_URI=os.getenv("RATELIMIT_STORAGE_URI", "memory://"),
        FORCE_HTTPS=os.getenv("FORCE_HTTPS", "true").lower() == "true",
        MAX_CONTENT_LENGTH=16 * 1024,
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )
    if config:
        app.config.update(config)
    if len(app.config["JWT_SECRET_KEY"].encode()) < 32:
        raise RuntimeError("JWT_SECRET must contain at least 32 bytes")

    app.logger.handlers.clear()
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter("%(message)s"))
    app.logger.addHandler(handler)
    app.logger.propagate = False
    app.logger.setLevel(logging.INFO)
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1)
    db.init_app(app)
    jwt.init_app(app)
    Talisman(app, force_https=app.config["FORCE_HTTPS"],
             strict_transport_security=True,
             content_security_policy={"default-src": "'none'"})
    limiter = Limiter(get_remote_address, app=app, headers_enabled=True)
    PrometheusMetrics(app, path="/metrics")

    @app.before_request
    def start_request():
        g.started = time.monotonic()
        g.request_id = request.headers.get("X-Request-ID", "")[:64] or uuid4().hex
        if request.path == "/metrics":
            try:
                internal = ipaddress.ip_address(request.remote_addr).is_private
            except ValueError:
                internal = False
            if not internal:
                return jsonify(error="forbidden"), 403

    @app.after_request
    def record_request(response):
        response.headers["X-Request-ID"] = g.get("request_id", uuid4().hex)
        response.headers["X-Content-Type-Options"] = "nosniff"
        if request.path.startswith("/auth") or request.path.startswith("/api"):
            response.headers["Cache-Control"] = "no-store"
        app.logger.info(json.dumps({"request_id": g.request_id, "method": request.method,
                                    "path": request.path, "status": response.status_code,
                                    "duration_ms": round((time.monotonic() - g.get("started", time.monotonic())) * 1000, 2)}))
        return response

    @app.errorhandler(413)
    def body_too_large(error):
        return jsonify(error="body_too_large"), 413

    @app.errorhandler(429)
    def rate_limited(error):
        return jsonify(error="rate_limited"), 429

    @app.get("/healthz")
    @app.get("/livez")
    def livez():
        return jsonify(status="ok")

    @app.get("/readyz")
    def readyz():
        try:
            db.session.execute(text("SELECT 1"))
        except Exception:
            return jsonify(status="unavailable"), 503
        return jsonify(status="ready")

    @app.post("/auth/login")
    @limiter.limit("5/minute;20/hour")
    def login():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or set(body) != {"email", "password"}:
            return jsonify(error="invalid_input"), 400
        email, password = body["email"], body["password"]
        if not isinstance(email, str) or not isinstance(password, str):
            return jsonify(error="invalid_input"), 400
        user = db.session.execute(db.select(User).filter_by(email=email.lower().strip())).scalar_one_or_none()
        if user is None or not check_password_hash(user.password_hash, password):
            return jsonify(error="invalid_credentials"), 401
        return jsonify(access_token=create_access_token(identity=str(user.id)))

    def order_input(partial=False):
        body = request.get_json(silent=True)
        allowed = {"item", "quantity"}
        if (not isinstance(body, dict) or not body or set(body) - allowed
                or (not partial and set(body) != allowed)):
            return None
        if "item" in body and (not isinstance(body["item"], str)
                               or not 1 <= len(body["item"].strip()) <= 200):
            return None
        if "quantity" in body and (type(body["quantity"]) is not int
                                   or not 1 <= body["quantity"] <= 10000):
            return None
        if "item" in body:
            body["item"] = body["item"].strip()
        return body

    def owned_order(order_id):
        order = db.session.get(Order, order_id)
        if order is None:
            return None, (jsonify(error="not_found"), 404)
        if order.owner_id != int(get_jwt_identity()):
            return None, (jsonify(error="forbidden"), 403)
        return order, None

    @app.get("/api/orders")
    @jwt_required()
    def list_orders():
        rows = db.session.execute(db.select(Order).filter_by(owner_id=int(get_jwt_identity()))
                                  .order_by(Order.id)).scalars()
        return jsonify(orders=[row.as_dict() for row in rows])

    @app.post("/api/orders")
    @jwt_required()
    @limiter.limit("10/minute", key_func=lambda: "user:" + get_jwt_identity())
    def create_order():
        data = order_input()
        if data is None:
            return jsonify(error="invalid_input"), 400
        order = Order(owner_id=int(get_jwt_identity()), **data)
        db.session.add(order)
        db.session.commit()
        return jsonify(order.as_dict()), 201, {"Location": f"/api/orders/{order.id}"}

    @app.get("/api/orders/<int:order_id>")
    @jwt_required()
    def get_order(order_id):
        order, error = owned_order(order_id)
        return error if error else jsonify(order.as_dict())

    @app.patch("/api/orders/<int:order_id>")
    @jwt_required()
    def update_order(order_id):
        order, error = owned_order(order_id)
        if error:
            return error
        data = order_input(partial=True)
        if data is None:
            return jsonify(error="invalid_input"), 400
        for key, value in data.items():
            setattr(order, key, value)
        db.session.commit()
        return jsonify(order.as_dict())

    @app.cli.command("init-demo")
    def init_demo():
        email, password = os.getenv("DEMO_EMAIL", ""), os.getenv("DEMO_PASSWORD", "")
        if not email or len(password) < 12:
            raise click.ClickException("Set DEMO_EMAIL and DEMO_PASSWORD (12+ characters)")
        db.create_all()
        if not db.session.execute(db.select(User).filter_by(email=email)).scalar_one_or_none():
            db.session.add(User(email=email, password_hash=generate_password_hash(password)))
            db.session.commit()
        click.echo("Demo account ready")

    return app
