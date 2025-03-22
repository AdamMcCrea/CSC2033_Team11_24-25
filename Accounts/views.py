import random
from datetime import datetime

from flask import request, session, flash, Blueprint, render_template, jsonify
from flask_mail import Message
import pywhatkit
from flask_wtf import form

from config import mail, User
from accounts.helpers import generate_otp

accounts_bp = Blueprint('accounts', __name__, template_folder='templates')




def registration():
    return

def login():
    return

@accounts_bp.route('/send_email_mfa', methods=['POST'])
def send_email_mfa():
    """sends an email pin"""
    try:
        email = request.form["email"]
        otp = generate_otp()

        # Email sending
        msg = Message("Your MFA Code", recipients=[email])
        msg.body = f"Your one-time password is : {otp}"
        mail.send(msg)

        return jsonify({"message": "MFA email sent successfully."}), 200

    except Exception as e:
        return f"Error: {e}"


@accounts_bp.route('/send_sms_mfa', methods=['POST'])
def send_sms_mfa():
    """sends an SMS pin via whatsapp web"""
    email = request.form["email"]
    otp = generate_otp()
    phone = User.query.filter_by(email=email).first().phone

    try:
        pywhatkit.sendwhatmsg(phone, f"Your MFA code is {otp}", datetime.now().hour, datetime.now().minute)
        return jsonify({"message": "MFA SMS sent successfully."}), 200
    except Exception as e:
        return f"Error: {e}"


