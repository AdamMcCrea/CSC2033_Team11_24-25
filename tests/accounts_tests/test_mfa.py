from datetime import datetime
from unittest.mock import patch

from flask import Flask, session
import pytest


from config import app, mail, db, User


@pytest.fixture
def client():
    """setting up test client and test mail / SMS mode"""
    app.config.update({
        "TESTING": True,
        "MAIL_SUPPRESS_SEND": True,

    })

    from accounts.views import accounts_bp
    app.register_blueprint(accounts_bp)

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
    db.drop_all()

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



def test_send_sms(client, init_database):
    """testing SMS sending"""
    with app.app_context():
        with patch("pywhatkit.sendwhatmsg") as mock_send_msg:
            email = "example@email.com"
            # simulate post request
            response = client.post("/send_sms_mfa", data={"email": email})

            # check response
            assert response.status_code == 200
            assert response.json == {"message":"MFA SMS sent successfully."}

            # check message sent correctly and in correct format
            mock_send_msg.assert_called_once_with(User.query.filter_by(email=email).first().phone,
                                                  f"Your MFA code is {session.get("otp")}",
                                                  datetime.now().hour,
                                                  datetime.now().minute)





