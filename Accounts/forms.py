from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, EqualTo, Email, regexp


class RegistrationForm(FlaskForm):
    email = StringField(validators=[Email(message="Email must be valid")])
    password = PasswordField(validators=DataRequired())
    confirm_password = PasswordField(validators=[DataRequired(),
                                                 EqualTo('password', message='Both passwords must be equal!')])
    phone = StringField(validators=[DataRequired()])
    submit = SubmitField

