from unittest import mock

import pyotp
import pytest
from flask import Flask
from flask_login import current_user, LoginManager
from config import User, db
from accounts.views import accounts_bp



@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    app.register_blueprint(accounts_bp)

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    with app.app_context():
        db.init_app(app)
        yield app

@pytest.fixture
def client(app):
    return app.test_client()



@pytest.fixture
def init_database(app):
    with app.app_context():
        db.create_all()

        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user", preference="LOWCAL")
        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        db.session.add(valid_user)
        db.session.commit()

        yield db
        db.drop_all()
        db.create_all()


def test_successful_registration(app, client, init_database):
    with app.app_context():
        with client:
            # Ensuring no user exists with the test email before registration
            existing_user = User.query.filter_by(email="newuser@email.com").first()
            assert existing_user is None

            # Sending registration request
            response = client.post("/registration", data={
                "email": "newuser@email.com",
                "password": "Password#123",
                "confirm_password": "Password#123",
                "preference": "LOWCAL",
                "phone": "07920945382"
            }, follow_redirects=True)

            user = User.query.filter_by(email="newuser@email.com").first()
            assert response.status_code == 200
            assert b"Account Created" in response.data
            assert b"Multi-Factor Authentication Setup" in response.data
            assert user


def test_same_email(app, client, init_database):
    with app.app_context():
        with client:

            response = client.post("/registration", data={
                "email": "valid@email.com",
                "password": "Password#123",
                "confirm_password": "Password#123",
                "preference": "LOWCAL",
                "phone": "07920945382"
            }, follow_redirects=True)
            assert response.status_code == 200
            assert b"Email is already in use" in response.data


def test_weak_password(app, client, init_database):
    with app.app_context():
        with client:
            # Ensuring no user exists with the test email before registration
            existing_user = User.query.filter_by(email="newuser@email.com").first()
            assert existing_user is None

            response = client.post("/registration", data={
                "email": "newuser@email.com",
                "password": "weak",
                "confirm_password": "weak",
                "preference": "LOWCAL",
                "phone": "07920945382"
            }, follow_redirects=True)
            assert response.status_code == 200
            assert b"Password must include" in response.data
