from datetime import datetime
from unittest import mock
from unittest.mock import patch

import pytest
from flask import session, Flask, get_flashed_messages
from flask_login import LoginManager
from pytest_mock import mocker

from accounts.forms import LoginForm
from accounts.helpers import generate_otp, verify_mfa
from config import db, User, mail, meal_preferences


@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["MAIL_DEFAULT_SENDER"] = "test@example.com"
    app.config["MAIL_TESTING"] = True

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    mail.init_app(app)

    # registering blueprints
    from accounts.views import accounts_bp

    app.register_blueprint(accounts_bp)


    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))


    with app.app_context():
        db.init_app(app)
        yield app

@pytest.fixture
def client(app):
    """setting up test client and test mail / SMS mode"""
    with app.app_context():
        with app.test_client() as client:
            yield client

@pytest.fixture
def init_database():
    """initialises DB and creates test user"""

    db.create_all()

    # creating test users, uri not needed but must not be null
    valid_user = User(email="example@email.com", phone="07456832759", role="end_user", password="secure password", preference=meal_preferences.EASY)
    valid_user.mfa_enabled = True
    valid_user.uri = "not_null"

    db.session.add(valid_user)
    db.session.commit()

    yield db
    db.session.remove()
    db.drop_all()
    db.create_all()

def test_send_email(app, client, init_database):
    """testing email sending"""
    with app.app_context():

        with mail.record_messages() as outbox:
            # simulate post request
            valid_user = User.query.filter_by(email="example@email.com").first()

            # mocking recaptcha
            with patch("flask_wtf.RecaptchaField.validate", return_value=True):

                # simulate post request
                response = client.post("/login", data={
                    "email": valid_user.email,
                    "request_pin": "Request Pin"
                }, follow_redirects=True)


                assert response.status_code == 200
                assert b"email sent, check your spam folder" in response.data

                # check email was successfully sent
                assert len(outbox) == 1
                msg = outbox[0]

                assert msg.subject == "Your MFA Code"
                assert msg.recipients == ["example@email.com"]
                assert msg.body == f"Your one-time password is : {session.get("otp")}"



def test_verify_mfa(app, client):
    """tests that verify_mfa() returns true when valid otp given"""
    with app.test_request_context():
        generate_otp()
        assert verify_mfa(session.get("otp"))





