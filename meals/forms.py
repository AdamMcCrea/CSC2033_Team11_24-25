from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class MealForm(FlaskForm):
    name = StringField(validators=[DataRequired()])
    description = TextAreaField(validators=[DataRequired()])
    ingredients = TextAreaField(validators=[DataRequired()])
    steps = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()
