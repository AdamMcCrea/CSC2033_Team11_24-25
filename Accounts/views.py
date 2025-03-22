import random

from flask import request, session, flash, Blueprint, render_template
from flask_mail import Message
from twilio.rest import Client

from config import mail

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')






def generate_otp():
    """generates random 6 number code"""
    return random.randint(100000, 999999)

def verify_mfa():
    """verifies MFA pin"""
    otp_entered = request.form.get('pin')
    return otp_entered == session.get('otp')


def registration():
    return

def login():
    return

@accounts_bp.route('/send_email_mfa', methods=['POST'])
def send_email_mfa():
    """sends an email pin"""
    try:
        email=request.form.get('email')
        otp = generate_otp()
        session['otp'] = otp

        # Email sending
        msg = Message("Your MFA Code ", recipients=[email])
        msg.body = f"Your one-time password is : {otp}"
        mail.send(msg)

        flash("MFA email sent successfully.", category="info")
    except Exception as e:
        return f"Error: {e}"


@accounts_bp.route('/send_sms_mfa', methods=['POST'])
def send_sms_mfa():
    """sends an SMS pin"""
    phone_number = request.form.get('phone_number')
    otp = generate_otp()
    session['otp'] = otp

    #Send SMS with Twilio
    send_sms(otp, phone_number)

    flash("SMS sent successfully", category="info")

#Verify SMS route
@app.route('/verify_sms_mfa', methods=['POST'])
def verify_sms_mfa():
    otp_entered = request.form.get('otp')

    if otp_entered == session.get('otp'):
        return jsonify({"message", "MFA successful"}), 200
    else:
        return jsonify({"message", "Invalid OTP"}), 400

