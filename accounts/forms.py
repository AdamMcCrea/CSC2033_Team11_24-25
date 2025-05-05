from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.fields.choices import SelectField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp

from config import meal_types


class LoginForm(FlaskForm):
    # validators to ensure value entered
    email = StringField(validators=[DataRequired(), Email()])
    password = PasswordField(validators=[DataRequired()])
    pin = StringField(validators=[DataRequired()])

    # recaptcha field
    recaptcha = RecaptchaField()

    # submit button
    submit = SubmitField()

class RegistrationForm(FlaskForm):
    email = StringField(validators=[DataRequired(), Email(message="Email must be valid")])
    phone = StringField(validators=[DataRequired()])
    preference = SelectField("Preferences", choices=[(m.name, m.value) for m in meal_types])

    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password', message='Both passwords must be equal!')])
    submit = SubmitField()