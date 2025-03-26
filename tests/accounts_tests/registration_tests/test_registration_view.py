import pyotp
import pytest
from flask import Flask
from flask_login import current_user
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

            # creating test users, uri not needed but must not be null
            valid_user = User(email="valid@email.com", phone="07456832759", password="secure password")
            valid_user.mfa_enabled = True
            valid_user.uri = "not_null"

            db.session.add(valid_user)
            db.session.commit()

            yield db
            db.drop_all()


def test_successful_registration(app, client, init_database):
    with app.app_context():
        with client:
            # Ensuring no user exists with the test email before registration
            existing_user = User.query.filter_by(email="newuser@email.com").first()
            assert existing_user is None

            # Sending registration request
            response = client.post("/registration", data={
                "email": "newuser@email.com",
                "password": "strongpassword",
                "confirm_password": "strongpassword",
                "phone": "07920945382"
            }, follow_redirects=True)

            # Verifying response
            assert response.status_code == 200
            assert b"Registration Successful" in response.data
            assert b"Login" in response.data


def test_wrong_email(app, client, init_database):
    with app.app_context():
        with client:
            # Ensuring no user exists with the test email before registration
            existing_user = User.query.filter_by(email="newuser@email.com").first()
            assert existing_user is None

            response = client.post("/registration", data={
                "email": "not email",
                "password": "strongpassword",
                "confirm_password": "strongpassword",
                "phone": "07920945382"
            }, follow_redirects=True)
            assert response.status_code == 200
            assert b"Invalid registration details" in response.data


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
                "phone": "07920945382"
            }, follow_redirects=True)
            assert response.status_code == 200
            assert b"Invalid registration details" in response.data
