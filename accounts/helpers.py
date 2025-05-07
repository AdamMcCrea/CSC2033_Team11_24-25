import random
from datetime import timedelta

from flask import session, flash, jsonify
from flask_login import current_user
from flask_mail import Message




def generate_otp():
    """generates random 6 number code"""
    otp = random.randint(100000, 999999)
    session['otp'] = str(otp)
    return otp

def verify_mfa(otp_entered):
    """verifies MFA pin"""
    return otp_entered == session.get('otp')



