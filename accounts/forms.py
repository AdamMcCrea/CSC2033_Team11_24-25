from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp


class LoginForm(FlaskForm):
    # validators to ensure value entered
    email = StringField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])
    pin = StringField(validators=[DataRequired()])

    # recaptcha for captcha test
    # recaptcha = RecaptchaField()

    # submit button
    submit = SubmitField()

class RegistrationForm(FlaskForm):
    email = StringField(validators=[DataRequired(), Email(message="Email must be valid")])
    phone = StringField(validators=[DataRequired()])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password', message='Both passwords must be equal!')])
    submit = SubmitField()