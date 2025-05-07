from datetime import datetime, timedelta
from unittest import mock

import pyotp
import pytest
from flask import Flask, url_for
from flask_login import current_user, LoginManager, login_user

from config import User, db, Meal, mail, meal_preferences, meal_types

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
    app.config['MAIL_DEFAULT_SENDER'] = 'mealplanner.eatwellproject@gmail.com'

    # registering blueprints
    from accounts.views import accounts_bp
    from meals.views import meals_bp
    app.register_blueprint(accounts_bp)
    app.register_blueprint(meals_bp)

    # Initializing LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    mail.init_app(app)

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
        valid_user = User(email="valid@email.com", phone="07456832759", password="secure password", role="end_user", preference="LOWCAL")
        valid_user.mfa_enabled = True
        valid_user.uri = "not_null"

        meal_example = Meal(valid_user.id, "meal example", "tasty meal", "shallots, salad, cheese"
                        , "steps1", 2, 2, 2, 2, 2, meal_preferences.EASY, meal_types.LUNCH)

        valid_user.current_meals = [meal_example]

        db.session.add(valid_user)
        db.session.add(meal_example)
        db.session.commit()

        yield db
        db.drop_all()
        db.create_all()



"""Test login is successful with correct credentials"""
def test_successful_login(app, client, init_database):

    with app.app_context():

        with client:
            # logs out user if a user is active
            if current_user:
                response = client.get("/logout")
                assert response.status_code == 302

            # creating valid response
            valid_user = User.query.filter_by(email="valid@email.com").first()
            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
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
            response = client.post("/login", data={"email": "badexample@email.com", "password":"secure password",
                                                     "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert  b"Invalid Login Credentials" in response.data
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
            db.session.commit()

            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                     "pin": "wrong"}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Multi-Factor Authentication Setup" in response.data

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
        for i in range(3):
            response = client.post("/login", data={"email": valid_user.email, "password": "wrong",
                                                   "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            assert response.status_code == 200
            assert b"Login Failed" in response.data

        assert response.status_code == 200
        assert b"Authentication attempts exceeded" in response.data
        assert not b"<form" not in response.data
        assert not current_user.is_authenticated

def test_login_time(app, client, init_database):
    """tests that after a week since the last meal choice, current_meals become past_meals"""
    with client:
        with mail.record_messages() as outbox:
            valid_user = User.query.filter_by(email="valid@email.com").first()
            valid_user.last_choice = datetime.now() - timedelta(weeks=57)
            db.session.commit()

            meal_example = valid_user.current_meals[0]

            response = client.post("/login", data={"email": valid_user.email, "password":"secure password",
                                                         "pin": pyotp.TOTP(valid_user.mfa_key).now()}, follow_redirects=True)

            valid_user = User.query.filter_by(email="valid@email.com").first()

            assert response.status_code == 200
            assert b"It has been a week since your last visit" in response.data
            assert valid_user.current_meals == []
            assert valid_user.past_meals == [meal_example]

            # check message successfully sent
            assert len(outbox) == 1
            msg = outbox[0]
            assert msg.subject == "You Must Select More Meals"
            assert msg.recipients == [valid_user.email]
            assert msg.body == "It has been a week since your last meal choice, so you must make new choices"

def test_get_end_time(app, client, init_database):
    with app.app_context():
        with app.test_request_context():
            valid_user = User.query.filter_by(email="valid@email.com").first()
            valid_user.last_choice = datetime.now()

            login_user(valid_user)

            actual_time = valid_user.get_end_time()

            # converting expected time into  n.o. seconds
            expected_time = max(0, int(timedelta(weeks=1).total_seconds()))

            # takes 1 second for calculation
            assert actual_time == expected_time - 1










# Also test user is redirected to places depending on roles and




