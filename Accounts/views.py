import pyotp
from flask import Blueprint, flash
from flask_login import current_user
from Accounts.forms import RegistrationForm
from config import User, db


accounts_bp = Blueprint('accounts', __name__, template_folder='templates')


@accounts_bp.route("/login", methods=['GET', 'POST'])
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
        # QR code is made for user
        new_user.uri = str(pyotp.totp.TOTP(new_user.mfa_key).provisioning_uri(form.email.data, 'Meal Planner'))
        new_user.set_password(new_user.password) # Hashes password
        db.session.add(new_user)
        db.session.commit()  # Commits to database
        flash('Account Created, but you need to set up MFA before logging in to the meal planner',
              category='success')
        # Return to MFA page
    # Return to registration page



