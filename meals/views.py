from flask import Blueprint, flash
from config import Meal, db
from flask_login import current_user, login_user, login_required
from meals.forms import MealForm
from sqlalchemy import desc

meals_bp = Blueprint('meals', __name__, template_folder='templates')


@meals_bp.route("/create")
@login_required
def create():
    form = MealForm()
    if form.validate_on_submit():
        new_meal = Meal(userid=current_user.get_id(), name=form.name.data, description=form.description.data,
                        ingredients=form.ingredients.data, cook_steps=form.steps.data, kcal=form.kcal.data, kJ=form.kJ.data,
                        fat=form.fat.data, carbohydrates=form.carbohydrates.data, protein=form.protein.data)

        db.add(new_meal)
        db.commit()
        #return redirct all meals
    # return render template meal page


def shopping_list():
    all_meals = Meal.query.order_by(desc('id')).all()
    for meal in all_meals:
        flash("For the meal"+meal.name)
        flash("You will need:\n" + meal.ingredients)

@meals_bp.route("/leftovers")
def leftover_list():

    leftover_list = []
    for meal in current_user.past_meals:
        ingredient_list = meal.ingredients.split(", ")

        for i in ingredient_list():
            if i not in leftover_list:
                leftover_list.append(i)
