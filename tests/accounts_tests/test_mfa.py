from datetime import datetime
from unittest import mock
from unittest.mock import patch

import pytest
from flask import session
from pytest_mock import mocker

from accounts.helpers import generate_otp, verify_mfa
from config import app, db, User, mail




@pytest.fixture
def client():
    """setting up test client and test mail / SMS mode"""
    with app.app_context():
        with app.test_client() as client:
            yield client

@pytest.fixture
def init_database():
    """initialises DB and creates test user"""

    db.create_all()

    # creating test users, uri not needed but must not be null
    valid_user = User(email="example@email.com", phone="07456832759", role="end_user", password="secure password")
    valid_user.mfa_enabled = True
    valid_user.uri = "not_null"

    db.session.add(valid_user)
    db.session.commit()

    yield db
    db.session.remove()
    db.drop_all()
    db.create_all()

def test_send_email(client):
    """testing email sending"""
    with app.app_context():

        with mail.record_messages() as outbox:
            # simulate post request
            response = client.post("/send_email_mfa", data={"email": "example@email.com"})

            #check response code
            assert response.status_code == 200
            assert response.json == {"message": "MFA email sent successfully."}

            # check email was successfully sent
            assert len(outbox) == 1
            msg = outbox[0]

            assert msg.subject == "Your MFA Code"
            assert msg.recipients == ["example@email.com"]
            assert msg.body == f"Your one-time password is : {session.get("otp")}"



# def test_send_sms(client, init_database):
#     """testing SMS sending"""
#     with app.app_context():
#         with patch("pywhatkit.sendwhatmsg") as mock_send_msg:
#             email = "example@email.com"
#             # simulate post request
#             response = client.post("/send_sms_mfa", data={"email": email})
#
#             # check response
#             assert response.status_code == 200
#             assert response.json == {"message":"MFA SMS sent successfully."}
#
#             # check message sent correctly and in correct format
#             mock_send_msg.assert_called_once_with(User.query.filter_by(email=email).first().phone,
#                                                   f"Your MFA code is {session.get("otp")}",
#                                                   datetime.now().hour,
#                                                   datetime.now().minute)

def test_verify_mfa(client):
    """tests that verify_mfa() returns true when valid otp given"""
    with app.test_request_context():
        generate_otp()
        assert verify_mfa(session.get("otp"))





