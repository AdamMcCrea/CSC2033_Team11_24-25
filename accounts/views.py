from datetime import datetime, timedelta

import pyotp
from flask import (
    request,
    session,
    flash,
    Blueprint,
    render_template,
    redirect,
    url_for,
)
from flask_login import current_user, login_user, login_required, logout_user
from flask_mail import Message
from werkzeug import Response

from meals.windows_and_overlays import unexpanded_meal_window

from accounts.forms import LoginForm, RegistrationForm, ChangePreferenceForm
from config import mail, User, db, limiter
from accounts.helpers import generate_otp
from security.security_logger import (
    log_user_login,
    log_user_registration,
    log_invalid_login_attempt,
)

accounts_bp = Blueprint("accounts", __name__, template_folder="templates")


@accounts_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("20 per minute", error_message="Too many requests")
def login() -> str | tuple | Response:
    """used to log the user in based on the information they provided in the LoginForm"""

    # checks if user referred from mfa setup, sets mfa_enabled to active if so
    referer = request.headers.get("Referer")

    # checks if user is already authenticated, redirects if so
    if current_user.is_authenticated:
        flash(
            "You are already logged in, you do not need to access this page",
            category="info",
        )
        return render_template("home/index.html")

    # initialising key value pair to keep track of authentication attempts so they can be limited
    if not session.get("auth"):
        session["auth"] = 0

    # initialising form and querying user from DB which has the same email as the one entered
    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(email=form.email.data).first()

        # if user was referred from mfa setup page, sets their mfa to enabled and doesn't make user go there again
        if referer == "accounts/setup_mfa.html":
            user.mfa_enabled = True
            db.session.commit()

        # if users clicked the button to send email, sends the email if email exists
        if form.request_pin.data:
            # generates email otp:
            otp = generate_otp()

            user = User.query.filter_by(email=form.email.data).first()

            # send email to the user containing otp if user's email exists in the db
            if user:
                send_email_mfa(form.email.data, otp)
            else:
                flash(
                    "This email is not linked to an account, please register",
                    category="danger",
                )
        else:

            # redirecting users to MFA setup page if mfa not enabled
            if (
                user
                and user.verify_password(form.password.data)
                and not user.verify_mfa(form.pin.data)
                and not user.mfa_enabled
            ):

                # Updating user's uri attribute as it will be null when user is queried from db
                user.uri = str(
                    pyotp.totp.TOTP(user.mfa_key).provisioning_uri(
                        user.email, "Meal Planner"
                    )
                )

                # setting the user's mfa to be enabled
                user.mfa_enabled = True
                db.session.commit()
                return (
                    render_template(
                        "accounts/setup_mfa.html", secret=user.mfa_key, uri=user.uri
                    ),
                    200,
                )

            # Checks if submitted email does not exist in the user DB, if it does not exist, authentication failed as
            # user does not exist
            # If the user does exist, checks if submitted / stored passwords and MFA pins match, authentication fails
            # if not
            if (
                user is None
                or not user.verify_password(form.password.data)
                or not user.verify_mfa(form.pin.data)
            ):
                # if authentication attempts failed, value which keeps track of n.o. attempts incremented, if n.o.
                # possible attempts exceeded, lock out user account and redirect to login page and hide form
                session["auth"] += 1

                # log failure to login
                log_invalid_login_attempt(
                    form.email.data, session["auth"], request.remote_addr
                )
                if session["auth"] >= 3:
                    flash(
                        "Login Failed: Authentication attempts exceeded",
                        category="danger",
                    )
                    return render_template("accounts/login.html", form=None)

                else:
                    flash(
                        "Login Failed: Invalid Login Credentials, Attempts remaining: {}".format(
                            3 - session["auth"]
                        ),
                        category="danger",
                    )

                return render_template("accounts/login.html", form=form)

            # Logging in user to login manager
            login_user(user)
            log_user_login(user, request.remote_addr)

            # resetting authentication attempts to 0 when auth successful
            session["auth"] = 0

            # setting mfa as enabled since user could log in:
            current_user.mfa_enabled = True
            db.session.commit()

            # checks if a week has occurred since last login, if it has, remove current meals, update past_meals and
            # send email alert
            if (
                current_user.last_choice is not None
                and datetime.now() - current_user.last_choice >= timedelta(weeks=1)
            ):
                flash(
                    "It has been a week since your last visit, so you must select new recipes",
                    category="info",
                )
                # Email sending
                msg = Message(
                    "You Must Select More Meals", recipients=[current_user.email]
                )
                msg.body = "It has been a week since your last meal choice, so you must make new choices"
                mail.send(msg)

                # updating current_meals and previous_meals
                for meal in current_user.current_meals:
                    current_user.past_meals.append(meal)
                current_user.current_meals = []
                current_user.leftover_list = ""
                current_user.shopping_list = ""
                db.session.commit()

            # redirects user to different page depending on role
            if current_user.role == "db_admin":
                return redirect("http://127.0.0.1:5000/admin")
            elif current_user.role == "sec_admin":
                return redirect(url_for("security.security_dashboard"))
            else:
                return render_template("home/index.html")

    # if form fails, user is prompted co complete captcha as this will by the only reason it fails thanks to JS on the
    # login page
    elif request.method == "POST":
        flash("Please complete the RECAPTCHA test", category="danger")

    else:
        print(f"Form Errors: {form.errors}")

    return render_template("accounts/login.html", form=form)


@accounts_bp.route("/logout")
@login_required
def logout() -> str:
    """logs the user out when pressed"""
    logout_user()
    return render_template("home/index.html")


@accounts_bp.route("/registration", methods=["GET", "POST"])
def registration() -> str:
    """allows the user to create an account with data added to the RegistrationForm"""

    # initial check to see if user has an account already
    if current_user.is_authenticated:
        flash("You already have an account!")
        return render_template("home/index.html")

    form = RegistrationForm()

    if form.validate_on_submit():
        # If email already linked to account, do not allow account creation
        if User.query.filter_by(
            email=form.email.data
        ).first():
            flash("Email is already in use", category="danger")
            # return to registration page
            return render_template("accounts/registration.html", form=form)

        # enforcing a strong password, page resets if password not strong enough
        if not strong_password(form.password.data):
            flash(
                "Password must include: between 8 and 15 characters, at least 1 uppercase letter, at least 1 "
                "lowercase letter, at least 1 digit and at least 1 special (non-word) character",
                category="danger",
            )
            return render_template("accounts/registration.html", form=form)

        # New user is created
        new_user = User(
            email=form.email.data,
            phone=form.phone.data,
            role="end_user",
            preference=form.preference.data,
            password=form.password.data,
        )

        # QR code is made for user
        new_user.uri = str(
            pyotp.totp.TOTP(new_user.mfa_key).provisioning_uri(
                form.email.data, "Meal Planner"
            )
        )

        db.session.add(new_user)

        # log event
        log_user_registration(new_user, request.remote_addr)
        flash(
            "Account Created, but you need to set up MFA before logging in to the meal planner",
            category="success",
        )
        # Return to MFA page, and setting user's mfa_enabled to true
        new_user.mfa_enabled = True
        db.session.commit()
        return render_template(
            "accounts/setup_mfa.html", secret=new_user.mfa_key, uri=new_user.uri
        )

    return render_template("accounts/registration.html", form=form)


def strong_password(password: str) -> bool:
    """checks if the given password is sufficiently strong (is between 8 and 15 chars, has a capital letter, lower case
    letter, number, and special character)"""
    if len(password) < 8 or len(password) > 15:  # Length check
        return False
    if not any(x.isupper() for x in password):  # Checks for a capital letter
        return False
    if not any(x.islower() for x in password):  # Checks for a lowercase letter
        return False
    if not any(x.isdigit() for x in password):  # Number check
        return False
    if not any(
        not x.isdigit() and not x.isalpha() for x in password
    ):  # Checks for a special character
        return False
    return True


def send_email_mfa(email: str, otp: int) -> None:
    """sends mfa pin via email to the given email """
    try:
        if email is not None:

            # Email sending
            msg = Message("Your MFA Code", recipients=[email])
            msg.body = f"Your one-time password is : {otp}"
            mail.send(msg)

            flash("email sent, check your spam folder", category="info")
        else:
            flash("No email is entered")

    except Exception as e:
        print(f"Error: {e}")


@accounts_bp.route("/setup_mfa")
def setup_mfa() -> str:
    return render_template("accounts/setup_mfa.html")


@accounts_bp.route("/account", methods=["GET", "POST"])
def account() -> str:
    """renders the account page with html generated from the unexpanded_meal_window to represent meal windows"""

    window = unexpanded_meal_window()

    return render_template(
        "accounts/account.html", unexpanded_render_all=window.acc_page_render_all()
    )


@accounts_bp.route("/account/change_preference", methods=["GET", "POST"])
def change_preference() -> Response | str:
    """allows the user to change their stored preference via a PreferenceForm"""
    form = ChangePreferenceForm()

    window = unexpanded_meal_window()

    if form.validate_on_submit():
        new_preference = form.preference.data

        current_user.preference = new_preference
        db.session.commit()
        flash("Preference updated", category="success")

        return redirect(url_for("accounts.account"))

    else:
        print(form.errors)

    return render_template(
        "accounts/account.html",
        unexpanded_render_all=window.acc_page_render_all(),
        form=form,
    )


@accounts_bp.route("/terms_and_conditions", methods=["GET"])
def terms() -> str:
    """renders the terms & conditions page, passing the url of the previous page so T&C page can redirect users back"""
    previous_page = request.referrer

    return render_template("accounts/terms.html", previous_page=previous_page)


@accounts_bp.route("/privacy_policy", methods=["GET"])
def privacy_policy() -> str:
    """renders the privacy policy page, passing the url of the previous page so the page can redirect users back"""
    previous_page = request.referrer

    return render_template("accounts/privacy_policy.html", previous_page=previous_page)
