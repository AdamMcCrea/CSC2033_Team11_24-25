from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired


class AddLeftoverForm(FlaskForm):
    """allows the user to add a leftover to their leftover_list"""

    item = StringField(validators=[DataRequired()])
    submit = SubmitField()


class AddMealReviewForm(FlaskForm):
    """allows the user to leave a review of a meal"""

    meal = StringField(validators=[DataRequired()])
    body = TextAreaField(validators=[DataRequired()])
    submit = SubmitField()


class SearchMealsForm(FlaskForm):
    """allows the user to search through the meals on the meal selection page"""

    search = StringField(validators=[DataRequired()])
    submit = SubmitField()


class AddIngredientForm(FlaskForm):
    """allows the user to add an ingredient to their shopping_list"""

    item = StringField(validators=[DataRequired()])
    submit = SubmitField()
