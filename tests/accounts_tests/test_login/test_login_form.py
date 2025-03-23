from unittest.mock import patch

import pytest
from flask import Flask

from accounts.forms import LoginForm


@pytest.fixture
def testapp():
    """creates test instance of app"""
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    app.config["RECAPTCHA_PUBLIC_KEY"] = "test" # enable CAPTCHA for test
    app.config["RECAPTCHA_PRIVATE_KEY"] = "test"
    with app.app_context():
        yield app



def test_login_form_valid(testapp):
    """tests form validates for valid data"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):

            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",

            })

            assert form.validate()

def test_login_form_invalid_email(testapp):
    """tests form fails to validate with invalid email"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example email",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()

def test_login_form_invalid_captcha(testapp):
    """tests form fails to validate incomplete captcha"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=False):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()

def test_login_form_empty(testapp):
    """tests form fails to validate when fields are empty"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "",
                "password": "",
                "pin": "",

            })

            assert not form.validate()


def test_login_form_no_email(testapp):
    """tests form fails to validate when email is empty"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "",
                "password": "password123",
                "pin": "1234",

            })

            assert not form.validate()


def test_login_form_no_pass(testapp):
    """tests form fails to validate when password is empty"""
    with patch("flask_wtf.RecaptchaField.validate", return_value=True):
        with testapp.app_context():
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "",
                "pin": "1234",
                "recaptcha": "valid_captcha"

            })

            assert not form.validate()


def test_login_form_no_pin(testapp):
    """tests form fails to validate when pin is empty"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "",
                "recaptcha": "valid_captcha"

            })
            assert not form.validate()


def test_login_form_submit_btn(testapp):
    """tests submit button is present in form"""
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = LoginForm(data={
                "email": "example@email.com",
                "password": "password123",
                "pin": "1234",
                "recaptcha": "valid_captcha"

            })

            assert form.submit

