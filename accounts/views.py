
import random
import pyotp
from datetime import datetime

import pyotp
from flask import request, session, flash, Blueprint, render_template, jsonify, url_for, redirect
from flask_login import current_user, login_user, login_required, logout_user

from markupsafe import Markup
from accounts.forms import RegistrationForm, LoginForm
from config import limiter, User, db


from flask import request, session, flash, Blueprint, render_template, jsonify, redirect, url_for

from flask_mail import Message
from flask_login import current_user, login_user, login_required, logout_user
from accounts.forms import RegistrationForm, LoginForm
import pywhatkit
from flask_wtf import form
from markupsafe import Markup


accounts_bp = Blueprint('accounts', __name__, template_folder='templates')

from accounts.forms import LoginForm, RegistrationForm
from config import mail, User, limiter, db
from accounts.helpers import generate_otp
from config import mail, User, db, limiter
from accounts.helpers import generate_otp
from security.security_logger import log_user_login, log_user_registration, log_invalid_login_attempt, log_unauthorized_access


accounts_bp = Blueprint('accounts', __name__, template_folder='templates')

@accounts_bp.route("/login", methods=['GET', 'POST'])
@limiter.limit("20 per minute", error_message="Too many requests")
def login():
    # checks if user is already authenticated, redirects if so
    if current_user.is_authenticated:
        flash("You are already logged in, you do not need to access this page", category="info")
        # REPLACE WITH URL FOR HOME PAGE
        # return redirect(url_for("posts.posts"))

    # initialising key value pair to keep track of authentication attempts so they can be limited
    if not session.get("auth"):
        session["auth"] = 0

    #initialising form and querying user from DB which has the same email as the one entered
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        # redirecting users to MFA setup page if mfa not enabled
        if (user and user.verify_password(form.password.data)
                and not user.verify_mfa(form.pin.data)
                and not user.mfa_enabled):
            flash("You have not enabled Multi-Factor Authentication. Please enable before logging in", category="success")

            # Updating user's uri attribute as it will be null when user is queried from db
            user.uri = str(pyotp.totp.TOTP(user.mfa_key).provisioning_uri(user.email, "Meal Planner"))
            return render_template("accounts/setup_mfa.html", secret = user.mfa_key, uri=user.uri)


        # Checks if user account is inactive, locks login if so, providing link to unlock account
        if user:
            if not user.is_active:
                flash(Markup("Login Failed: Account is locked, click here to unlock account"), category="danger")
                return render_template("accounts/login.html", form=form)


        # Checks if submitted email does not exist in the user DB, if it does not exist, authentication failed as user does not exist
        # If the user does exist, checks if submitted / stored passwords and MFA pins match, authentication failed if not
        if (not user
                or not user.verify_password(form.password.data)
                or not user.verify_mfa(form.pin.data)):
            # if authentication attempts failed, value which keeps track of n.o. attempts incremented, if n.o. possible
            # attempts exceeded, lock out user account and redirect to login page and hide form with link to reset
            session["auth"] += 1
            log_invalid_login_attempt(form.email.data, session["auth"], request.remote_addr)
            if session["auth"] >= 3:
                if user:
                    flash(Markup("Login Failed: Authentication attempts exceeded, click <a href={}>here</a> to unlock account".format(
                        url_for("accounts.unlock", userid=user.id))), category="danger")
                    user.active = False
                    db.session.commit()


                else:
                    flash("Login Failed: Authentication attempts exceeded", category="danger")

            else:
                flash("Login Failed: Incorrect Login Credentials, Attempts remaining: {}".format(3 - session["auth"]), category="danger")

            return render_template("accounts/login.html", form=form)

        #Logging in user to login manager
        user.active = True
        login_user(user)
        log_user_login(user, request.remote_addr)



        #resetting authentication attempts to 0 when auth successful
        session["auth"] = 0

        #setting MFA to true if successfully logged in
        if not user.mfa_enabled:
            user.mfa_enabled = True
            db.session.commit()

        flash("Login Successful", category="success")

        # redirects user to different page depending on role
        if current_user.role == "db_admin":
            return redirect("http://127.0.0.1:5000/admin")
        elif current_user.role == "sec_admin":
            return redirect(url_for("security.security"))
        else:
            # CHANGE THIS:
            return render_template("home/index.html")

    return render_template("accounts/login.html", form=form)

@accounts_bp.route("/logout")
@login_required
# logs out user when logout pressed and returns user to home page
def logout():
    logout_user()
    return render_template("home/index.html")

@accounts_bp.route("/registration", methods=['GET', 'POST'])
def registration():
    if current_user.is_authenticated: # If user has account
        flash("You already have an account!")
        return redirect(url_for('home.index'))
    form = RegistrationForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first(): # If email already linked to account
            flash('Email is already in use', category="danger")
            # return to registration page
            return render_template('accounts/registration.html', form=form)

        if not strong_password(form.password.data):
            flash("Password must include: between 8 and 15 characters, at least 1 uppercase letter,at least 1 "
                  "lowercase letter, at least 1 digit and at least 1 special (non-word) character", category="danger")
            return render_template('accounts/registration.html', form=form)

        # New user is created
        new_user = User(email=form.email.data,
                        phone=form.phone.data,
                        role='end_user',
                        password=form.password.data
                        )

        # QR code is made for user
        new_user.uri = str(pyotp.totp.TOTP(new_user.mfa_key).provisioning_uri(form.email.data, 'Meal Planner'))

        db.session.add(new_user)
        db.session.commit()  # Commits to database
        log_user_registration(new_user, request.remote_addr)
        flash('Account Created, but you need to set up MFA before logging in to the meal planner',
              category='success')
        # Return to MFA page
        return render_template('accounts/setup_mfa.html', secret=new_user.mfa_key, uri=new_user.uri)
    # Return to registration page
    return render_template('accounts/registration.html', form=form)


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


@accounts_bp.route("/terms")
def terms():
    return render_template("accounts/terms.html")

@accounts_bp.route('/setup_mfa')
def setup_mfa():
    return render_template('accounts/setup_mfa.html')
