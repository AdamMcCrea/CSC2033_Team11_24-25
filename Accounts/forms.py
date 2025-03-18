from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Length, Regexp, Email

class LoginForm(FlaskForm):
    # validators to ensure value entered
    email = StringField(validators=[DataRequired(), Email(message="Please enter a valid email address")])
    password = PasswordField(validators=[DataRequired()])
    pin = StringField(validators=[DataRequired()])

    # recaptcha for captcha test
    recaptcha = RecaptchaField()

    # submit button
    submit = SubmitField()