from unittest.mock import patch

import pytest
from flask import Flask

from accounts.forms import RegistrationForm


@pytest.fixture
def testapp():
    """creates test instance of app"""
    app = Flask(__name__)
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False  # Disable CSRF for testing
    with app.app_context():
        yield app


def test_registration_form_valid(testapp):
    """tests form validates for valid data"""
    with testapp.app_context():
        form = RegistrationForm(data={
            "email": "example@email.com",
            "password": "password123",
            "confirm_password": "password123",
            "phone": "07940350985",
            "preference": "LOWCAL"
        })
        assert form.validate()


def test_registration_form_invalid_email(testapp):
    with testapp.app_context():
        form = RegistrationForm(data={
            "email": "example email",
            "password": "password123",
            "confirm_password": "password123",
            "phone": "07940350985"

        })

        assert not form.validate()


def test_registration_form_different_passwords(testapp):
    with testapp.app_context():
        form = RegistrationForm(data={
            "email": "example email",
            "password": "password123",
            "confirm_password": "password12345",
            "phone": "07940350985"
        })

        assert not form.validate()


def test_registration_form_weak_password(testapp):
    with testapp.app_context():
        form = RegistrationForm(data={
            "email": "example email",
            "password": "password123",
            "confirm_password": "p",
            "phone": "p"
        })

        assert not form.validate()


def test_registration_form_empty(testapp):
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = RegistrationForm(data={
                "email": "",
                "password": "",
                "confirm_password": "",
                "phone": ""

            })

            assert not form.validate()


def test_registration_form_submit_btn(testapp):
    with testapp.app_context():
        with patch("flask_wtf.RecaptchaField.validate", return_value=True):
            form = RegistrationForm(data={
                "email": "example@email.com",
                "password": "password123",
                "confirm_password": "password123",
                "phone": "07940350985"

            })

            assert form.submit
