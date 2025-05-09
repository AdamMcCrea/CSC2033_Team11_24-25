import enum

from flask_wtf import FlaskForm, RecaptchaField
from wtforms import StringField, PasswordField, SubmitField
from wtforms.fields.choices import SelectField
from wtforms.validators import DataRequired, Email, EqualTo


class meal_preferences(enum.Enum):
    """represents user preferences for meals, selected upon registration"""

    LOWCOST = "Low Cost"
    VEGETARIAN = "Vegetarian"
    EASY = "Easy"
    FAST = "Fast"
    LOWCAL = "Low Cal"
    HIGHPROTEIN = "High Protein"


class LoginForm(FlaskForm):
    """form used by the user to input data to login"""

    # validators to ensure value entered
    email = StringField(validators=[DataRequired(), Email()])
    password = PasswordField()
    pin = StringField()

    # recaptcha field
    recaptcha = RecaptchaField()

    # button to send pin via email
    request_pin = SubmitField()

    # submit button
    submit = SubmitField()


class RegistrationForm(FlaskForm):
    """form used by the user to input data while registering an account"""

    email = StringField(
        validators=[DataRequired(), Email(message="Email must be valid")]
    )
    phone = StringField(validators=[DataRequired()])
    preference = SelectField(
        "Preferences", choices=[(m.name, m.value) for m in meal_preferences]
    )

    password = PasswordField(validators=[DataRequired()])
    confirm_password = PasswordField(
        validators=[
            DataRequired(),
            EqualTo("password", message="Both passwords must be equal!"),
        ]
    )
    submit = SubmitField()


class ChangePreferenceForm(FlaskForm):
    """form used by user to change their preference in the account page"""

    preference = SelectField(
        "Preference", choices=[(m.name, m.value) for m in meal_preferences]
    )

    submit = SubmitField()
