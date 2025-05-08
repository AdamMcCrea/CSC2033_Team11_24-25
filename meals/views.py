from datetime import datetime

from flask import Blueprint, flash, render_template, url_for
from unicodedata import category
from werkzeug.utils import redirect

from config import Meal, db, User, Review
from flask_login import current_user, login_user, login_required
from meals.forms import MealForm, AddLeftoverForm, AddMealReviewForm, SearchMealsForm
from sqlalchemy import desc

from meals.helpers import generate_leftover_list
from meals.windows_and_overlays import unexpanded_meal_window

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



@meals_bp.route("/leftovers", methods=['GET', 'POST'])
def leftover_list():

    if not current_user.get_leftover_list():
        leftover_list = generate_leftover_list()

    else:
        leftover_list = current_user.leftover_list
        leftover_list = leftover_list.split(", ")


    return render_template("meals/leftovers.html", leftover_list=leftover_list)

@meals_bp.route("/remove_leftover/<string:leftover>", methods=['GET'])
def remove_leftover(leftover):

    leftover_list = current_user.leftover_list.split(", ")
    leftover_list.remove(leftover)

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()

    return redirect(url_for("meals.leftover_list"))


@meals_bp.route("/add_leftover", methods=['GET', 'POST'])
def add_leftover():

    add_form = AddLeftoverForm()
    leftover_list = current_user.leftover_list.split(", ")

    if add_form.validate_on_submit():
        if add_form.item.data in leftover_list:
            flash("Leftover is already stored", category="danger")
        else:
            leftover_list.append(add_form.item.data)

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()

    return render_template("meals/leftovers.html", leftover_list=leftover_list, form=add_form)


@meals_bp.route("/add_review", methods=['GET', 'POST'])
def add_review():

    add_form = AddMealReviewForm()
    all_meals = Meal.query.order_by(desc('id')).all()

    for meal in all_meals:
        if add_form.meal.data == meal.name:
            if add_form.validate_on_submit():
                new_review = Review(target_meal=add_form.meal.data, body=add_form.body.data)

                meal.all_reviews.add(new_review)

                db.add(new_review)
                db.commit()
        else:
            flash("Selected meal does not exist", category="danger")

    return render_template("meals/reviews.html", form=add_form)

@meals_bp.route("/meal_selection", methods=['GET', 'POST'])
def meal_selection():
    window = unexpanded_meal_window()

    return render_template("meals/meal_selection.html", meals = window.meal_page_render_all())

@meals_bp.route("/add_meal/<meal_id>", methods=['GET', 'POST'])
def add_meal(meal_id):

    selected_meal = Meal.query.filter_by(id=meal_id).first()

    if len(current_user.current_meals) >= 7:
        flash("You have selected too many meals, remove some before adding others", category="danger")

    elif selected_meal in current_user.current_meals:
        flash("You have already added this meal", category="danger")

    else:
        current_user.current_meals.append(selected_meal)
        current_user.last_choice = datetime.now()
        db.session.commit()
        flash("Meal Added", category="success")

    return redirect(url_for("meals.meal_selection"))

@meals_bp.route("/remove_meal/<meal_id>", methods=['GET', 'POST'])
def remove_meal(meal_id):

    selected = Meal.query.filter_by(id=meal_id).first()

    if selected in current_user.current_meals:
        current_user.current_meals.remove(selected)
        if len(current_user.current_meals) == 0:
            current_user.last_choice = None

        db.session.commit()
        flash("Meal Removed", category="success")

    return redirect(url_for("accounts.account"))

@meals_bp.route("/search_meals", methods=['GET', 'POST'])
def search_meals():

    form = SearchMealsForm()
    window = unexpanded_meal_window()

    if form.validate_on_submit():

        search_term = form.search.data

        window_render = window.meal_page_render_search(search_term)

        return render_template("meals/meal_selection.html", meals = window_render, form=form)

    else:
        return render_template("meals/meal_selection.html", meals=window.meal_page_render_all(), form=form)




