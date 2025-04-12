import pyotp
import pytest
from flask import Flask
from flask_login import current_user, LoginManager

from config import db, User

""" creates test instance of app """
@pytest.fixture
def app():
    app = Flask(__name__, template_folder="../../../templates")
    app.config["TESTING"] = True
    app.config["SECRET_KEY"] = "Test"
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test"  # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"

    # registering blueprints
    from accounts.views import accounts_bp
    app.register_blueprint(accounts_bp, name="test")

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))


    with app.app_context():
        db.init_app(app)
        yield app

"""Create a test client from the Flask app"""
@pytest.fixture
def client(app):
    return app.test_client()

""" creates test database """
@pytest.fixture
def init_database(app):
    with app.app_context():
        db.create_all()

        # creating test users, uri not needed but must not be null
        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user")
        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        db.session.add(valid_user)
        db.session.commit()

        yield db
        db.drop_all()



"""Test login is successful with correct credentials"""
def test_successful_login(app, client, init_database):

    with app.app_context():

        with client:
            # ensures logging out users works
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302

            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Login Successful" in response.data
            assert b"Home" in response.data
            assert current_user.is_authenticated

"""Test login is not successful with incorrect password"""
def test_wrong_password(app, client, init_database):

    with app.app_context():

        with client:
            # ensures logging out users works
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302

            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            response = client.post("/login", data={"email": valid_user.email, "password":"wrong",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Invalid Login Credentials" in response.data
            assert not current_user.is_authenticated

"""Test login is not successful with incorrect pin"""
def test_wrong_pin(app, client, init_database):

    with app.app_context():

        with client:
            # ensures logging out users works
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302

            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                     "pin": "incorrect"}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Invalid Login Credentials" in response.data
            assert not current_user.is_authenticated

"""Test login is not successful with incorrect email"""
def test_wrong_email(app, client, init_database):

    with app.app_context():

        with client:
            # ensures logging out users works
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302

            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            response = client.post("/login", data={"email": "not an email", "password":"secure password",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Invalid Login Credentials" in response.data
            assert not current_user.is_authenticated

"""tests login redirects user to mfa page when successful login but mfa not enabled"""
def test_successful_login_no_mfa(app, client, init_database):

    with app.app_context():

        with client:
            # ensures logging out users works
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302



            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            valid_user.mfa_enabled = False

            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Setup MFA" in response.data
            assert not current_user.is_authenticated

"""ensures test hides form when login attempts exceeded"""
def test_login_attempts_exceeded(app, client, init_database):
    with client:
        # ensures logging out users works
        if current_user:
            response = client.get("/logout")
            assert response.status_code == 302

        # creating valid response
        valid_user = User.query.filter_by(email="valid@email.com").first()
        valid_user.mfa_enabled = False

        # 3 unsuccessful log ins
        for i in range(2):
            response = client.post("/login", data={"email": valid_user.email, "password": "wrong",
                                                   "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Invalid Login Credentials" in response.data

        assert response.status_code == 200
        assert b"Authentication attempts exceeded" in response.data
        assert not b"<form" not in response.data
        assert not current_user.is_authenticated

# Also test user is redirected to places depending on roles and




