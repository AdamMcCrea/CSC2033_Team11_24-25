
from flask import Flask, session
import pytest


from app import send_email_mfa
from config import app, mail

@pytest.fixture
def client():
    """setting up test client and test mail / SMS mode"""
    app.config.update({
        "TESTING": True,
        "MAIL_SUPPRESS_SEND": True,

    })

    with app.test_client() as client:
        with app.app_context():
            yield client

def test_send_email(client):
    """testing email sending"""
    with app.app_context():

        with mail.record_messages() as outbox:
            # simulate post request
            response = client.post("/send_email_mfa", data={"email": "example@email.com"})

            #check response and code
            assert response.status_code == 200
            assert response.json == {"message": "MFA email sent successfully."}

            # check email was successfully sent
            assert len(outbox) == 1
            msg = outbox[0]

            assert msg.subject == "Your MFA code"
            assert msg.recipients == ["example@email.com"]
            assert msg.body == f"Your one-time password is : {session.get("otp")}"



def test_send_sms(client):
    """testing SMS sending"""


