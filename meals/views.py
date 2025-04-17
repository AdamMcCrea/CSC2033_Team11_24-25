from flask import Blueprint
from config import Meal, db
from flask_login import current_user, login_user, login_required
from meals.forms import MealForm

meals_bp = Blueprint('meals', __name__, template_folder='templates')


@meals_bp.route("/create")
@login_required
def create():
    form = MealForm()
    if form.validate_on_submit():
        new_meal = Meal(userid=current_user.get_id(), name=form.name.data, description=form.description.data,
                        ingredients=form.ingredients.data, cook_steps=form.steps.data)

        db.add(new_meal)
        db.commit()
        #return redirct all meals
    # return render template meal page
