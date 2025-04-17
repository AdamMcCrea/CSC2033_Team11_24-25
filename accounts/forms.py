from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo


class RegistrationForm(FlaskForm):
    email = StringField(validators=[DataRequired(), Email(message="Email must be valid")])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password', message='Both passwords must be equal!')])
    phone = StringField(validators=[DataRequired()])
    submit = SubmitField


class LoginForm(FlaskForm):
    # validators to ensure value entered
    email = StringField(validators=[DataRequired(), Email(message="Please enter a valid email address")])
    password = PasswordField(validators=[DataRequired()])
    pin = StringField(validators=[DataRequired()])

    # recaptcha for captcha test
    recaptcha = RecaptchaField()

    # submit button
    submit = SubmitField()
