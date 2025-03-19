from unittest.mock import patch

import pytest
from flask import Flask

from accounts.forms import LoginForm

# run test instance of app
@pytest.fixture
def app():
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test" # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    with app.app_context():
        yield app


# tests form validates for valid data
def test_login_form_valid(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):

            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",

            })

            assert form.validate()

# tests form fails to validate with invalid email
def test_login_form_invalid_email(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example email",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()

# tests form fails to validate incomplete captcha
def test_login_form_invalid_captcha(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=False):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()

# tests form fails to validate when fields are empty
def test_login_form_empty(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "",
                "password": "",
                "pin": "",

            })

            assert not form.validate()

# tests form fails to validate when email is empty
def test_login_form_no_email(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()

# tests form fails to validate when password is empty
def test_login_form_no_pass(app):
    with patch("flask_wtf.RecaptchaField.validate", return_value=True):
        with app.app_context():
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "",
                "pin": "1234",
                "recaptcha": "valid_captcha"

            })

            assert not form.validate()

# tests form fails to validate when pin is empty
def test_login_form_no_pin(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "",
                "recaptcha": "valid_captcha"

            })
            assert not form.validate()

# tests submit button is present in form
def test_login_form_submit_btn(app):
    with app.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",
                "recaptcha": "valid_captcha"

            })

            assert form.submit

