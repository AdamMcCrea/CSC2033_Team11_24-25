from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email

class LoginForm(FlaskForm):
    # validators to ensure value entered and valid email
    email = StringField(validators=[DataRequired(), Email(message="Please enter a valid email address")])
    password = PasswordField(validators=[DataRequired()])
    pin = StringField(validators=[DataRequired()])

    # recaptcha for captcha test
    recaptcha = RecaptchaField()

    # submit button
    submit = SubmitField()