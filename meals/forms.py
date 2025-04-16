from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class MealForm(FlaskForm):
    meal_name = StringField(validators=[DataRequired()])
    meal_description = TextAreaField(validators=[DataRequired()])
    meal_ingredients = TextAreaField(validators=[DataRequired()])
    meal_steps = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()
