import random

from flask import session


def generate_otp() -> int:
    """generates random 6 number code"""
    otp = random.randint(100000, 999999)
    session["otp"] = str(otp)
    return otp


def verify_mfa(otp_entered: int) -> bool:
    """verifies MFA pin against generated code"""
    return otp_entered == session.get("otp")
