import pyotp
from flask import Blueprint, flash
from flask_login import current_user
from Accounts.forms import RegistrationForm
from config import User, db


accounts_bp = Blueprint('Accounts', __name__, template_folder='templates')



@accounts_bp.route("/registration", methods=['GET', 'POST'])
def registration():
    if current_user.is_authenticated: # If user has account
        flash("You already have an account!")
        # Return to main page
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first(): # If email already linked to account
            flash('Email is already in use', category="danger")
            # return to registration page

        # New user is created
        new_user = User(email=form.email.data,
                        phone=form.phone.data,
                        password=form.password.data
                        )
        if not strong_password(new_user.password):
            flash("Password must include: between 8 and 15 characters, at least 1 uppercase letter,at least 1 "
                  "lowercase letter, at least 1 digit and at least 1 special (non-word) character")
        # QR code is made for user
        new_user.uri = str(pyotp.totp.TOTP(new_user.mfa_key).provisioning_uri(form.email.data, 'Meal Planner'))
        new_user.set_password(new_user.password)  # Hashes password
        db.session.add(new_user)
        db.session.commit()  # Commits to database
        flash('Account Created, but you need to set up MFA before logging in to the meal planner',
              category='success')
        # Return to MFA page
    # Return to registration page


def strong_password(password):
    if len(password) < 8 or len(password) > 15:  # Length check
        return False
    if not any(x.isupper() for x in password):  # Checks for a capital letter
        return False
    if not any(x.islower() for x in password):  # Checks for a lowercase letter
        return False
    if not any(x.isdigit() for x in password):  # Number check
        return False
    if not any(not x.isdigit() and not x.isalpha() for x in password):  # Checks for a special character
        return False
    return True


