import random
from datetime import timedelta

from flask import session
from flask_login import current_user


def generate_otp():
    """generates random 6 number code"""
    otp = random.randint(100000, 999999)
    session['otp'] = otp
    return otp

def verify_mfa(otp_entered):
    """verifies MFA pin"""
    return otp_entered == session.get('otp')

def get_end_time():
    """returns the time when user's must make new meal choices"""
    stored_date = current_user.last_choice()
    end_time = stored_date + timedelta(weeks=1)
    return end_time