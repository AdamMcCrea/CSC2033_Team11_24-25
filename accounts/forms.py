from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Email


class RegistrationForm(FlaskForm):
    email = StringField(validators=[DataRequired(), Email(message="Email must be valid")])
    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password', message='Both passwords must be equal!')])
    phone = StringField(validators=[DataRequired()])
    submit = SubmitField

