from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class MealForm(FlaskForm):
    name = StringField(validators=[DataRequired()])
    description = TextAreaField(validators=[DataRequired()])
    ingredients = TextAreaField(validators=[DataRequired()])
    steps = TextAreaField(validators=[DataRequired()])
    kcal = StringField(validators=[DataRequired()])
    kJ = StringField(validators=[DataRequired()])
    fat = StringField(validators=[DataRequired()])
    carbohydrates = StringField(validators=[DataRequired()])
    protein = StringField(validators=[DataRequired()])
    submit = SubmitField()


class AddLeftoverForm(FlaskForm):
    item = StringField(validators=[DataRequired()])
    submit = SubmitField()


class AddMealReviewForm(FlaskForm):
    meal = StringField(validators=[DataRequired()])
    body = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()


class SearchMealsForm(FlaskForm):
    search = StringField(validators=[DataRequired()])
    submit = SubmitField()


class AddIngredientForm(FlaskForm):
    item = StringField(validators=[DataRequired()])
    submit = SubmitField()
