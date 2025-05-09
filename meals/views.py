from datetime import datetime

from flask import Blueprint, flash, render_template, url_for
from flask_login import current_user
from flask_mail import Message
from sqlalchemy import desc
from werkzeug.utils import redirect
from werkzeug.wrappers import Response

from config import Meal, db, Review, mail
from meals.forms import (
    AddLeftoverForm,
    AddMealReviewForm,
    AddIngredientForm,
    SearchMealsForm,
)
from meals.helpers import (
    generate_leftover_list,
    generate_shopping_list,
    add_shopping_list,
    remove_shopping_list,
)
from meals.windows_and_overlays import unexpanded_meal_window

meals_bp = Blueprint("meals", __name__, template_folder="templates")


@meals_bp.route("/leftovers", methods=["GET", "POST"])
def leftover_list() -> str:
    """renders the leftover page, generating a leftover list based on previous meals if the user does not have one"""

    if not current_user.get_leftover_list():
        leftover_list = generate_leftover_list()

    else:
        # converting string from db to list
        leftover_list = current_user.leftover_list
        leftover_list = leftover_list.split(", ")  # type: ignore

    return render_template("meals/leftovers.html", leftover_list=leftover_list)


@meals_bp.route("/remove_leftover/<string:leftover>", methods=["GET"])
def remove_leftover(leftover: str) -> Response:
    """removes a given leftover from the user's leftover list using the """

    leftover_list = current_user.leftover_list.split(", ")
    leftover_list.remove(leftover)

    flash("Leftover Removed", category="success")

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()

    return redirect(url_for("meals.leftover_list"))


@meals_bp.route("/add_leftover", methods=["GET", "POST"])
def add_leftover() -> str:
    """adds a leftover to the user's list, provided by the user via the leftover form"""

    add_form = AddLeftoverForm()
    leftover_list = current_user.leftover_list.split(", ")

    if add_form.validate_on_submit():
        if add_form.item.data in leftover_list:
            flash("Leftover is already stored", category="danger")
        else:
            flash("Leftover Added", category="success")
            leftover_list.append(add_form.item.data)

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()

    return render_template(
        "meals/leftovers.html", leftover_list=leftover_list, form=add_form
    )


@meals_bp.route("/add_review", methods=["GET", "POST"])
def add_review() -> str:
    """adds a review (provided by user via the review form) to a meal"""

    add_form = AddMealReviewForm()
    all_meals = Meal.query.order_by(desc("id")).all()

    for meal in all_meals:
        if add_form.meal.data == meal.name:
            if add_form.validate_on_submit():
                new_review = Review(
                    target_meal=add_form.meal.data, body=add_form.body.data
                )

                meal.all_reviews.add(new_review)

                db.add(new_review)
                db.commit()
        else:
            flash("Selected meal does not exist", category="danger")

    return render_template("meals/reviews.html", form=add_form)


@meals_bp.route("/meal_selection", methods=["GET", "POST"])
def meal_selection() -> str:
    """renders the meal selection screen, using unexpanded_meal_window to render all meals as windows"""
    window = unexpanded_meal_window()

    return render_template(
        "meals/meal_selection.html", meals=window.meal_page_render_all()
    )


@meals_bp.route("/add_meal/<meal_id>", methods=["GET", "POST"])
def add_meal(meal_id: int) -> Response:
    """adds a given meal to the user's current_meals list, if it was not added before """

    selected_meal = Meal.query.filter_by(id=meal_id).first()

    if len(current_user.current_meals) >= 7:
        flash(
            "You have selected too many meals, remove some before adding others",
            category="danger",
        )

    elif selected_meal in current_user.current_meals:
        flash("You have already added this meal", category="danger")

    else:
        current_user.current_meals.append(selected_meal)
        current_user.last_choice = datetime.now()
        db.session.commit()
        flash("Meal Added", category="success")
        if current_user.shopping_list:
            add_shopping_list()

    return redirect(url_for("meals.meal_selection"))


@meals_bp.route("/remove_meal/<meal_id>", methods=["GET", "POST"])
def remove_meal(meal_id: int) -> Response:
    """removes a given meal from the user's current_meals list"""

    selected = Meal.query.filter_by(id=meal_id).first()

    if selected in current_user.current_meals:
        current_user.current_meals.remove(selected)
        if len(current_user.current_meals) == 0:
            current_user.last_choice = None

        db.session.commit()
        if current_user.shopping_list:
            remove_shopping_list(selected)
        flash("Meal Removed", category="success")

    return redirect(url_for("accounts.account"))


@meals_bp.route("/search_meals", methods=["GET", "POST"])
def search_meals() -> str:
    """searches through the names of meals with a user supplied search term via the search meals form"""

    form = SearchMealsForm()
    window = unexpanded_meal_window()

    if form.validate_on_submit():

        search_term = form.search.data

        window_render = window.meal_page_render_search(search_term)

        return render_template(
            "meals/meal_selection.html", meals=window_render, form=form
        )

    else:
        return render_template(
            "meals/meal_selection.html", meals=window.meal_page_render_all(), form=form
        )


@meals_bp.route("/shopping_list", methods=["GET", "POST"])
def shopping_list() -> str:
    """renders the shopping list page, generating a shopping list for the user if they do not have one"""
    if not current_user.get_shopping_list():
        shopping_list = generate_shopping_list()

    else:
        # converting shopping list from db to string
        shopping_list = current_user.shopping_list
        shopping_list = shopping_list.split(", ")  # type: ignore

    return render_template("meals/shopping_list.html", shopping_list=shopping_list)


@meals_bp.route("/add_ingredient", methods=["GET", "POST"])
def add_ingredient() -> str:
    """adds an ingredient to the user's shopping list, ingredient provided by user via add form"""
    add_form = AddIngredientForm()
    shopping_list = current_user.shopping_list.split(", ")

    if add_form.validate_on_submit():
        if add_form.item.data in shopping_list:
            flash("Ingredient is already stored", category="danger")
        else:
            shopping_list.append(add_form.item.data)

    current_user.shopping_list = ", ".join(shopping_list)
    db.session.commit()

    return render_template(
        "meals/shopping_list.html", shopping_list=shopping_list, form=add_form
    )


@meals_bp.route("/remove_ingredient/<string:ingredient>", methods=["GET", "POST"])
def remove_ingredient(ingredient: str) -> Response:
    """removes a given ingredient from the user's shopping list"""
    shopping_list = current_user.shopping_list.split(", ")
    shopping_list.remove(ingredient)

    current_user.shopping_list = ", ".join(shopping_list)
    db.session.commit()

    flash("Ingredient Removed", category="success")

    return redirect(url_for("meals.shopping_list"))


@meals_bp.route("/send_email_ingredients", methods=["GET", "POST"])
def send_email_ingredients() -> Response:
    """sends the user an email containing their shopping list as long as it isn't empty"""

    shopping_list = current_user.shopping_list.split(", ")
    print(shopping_list)
    # shopping_list.remove("")

    if len(shopping_list) > 0:
        msg = Message("Your Shopping List", recipients=[current_user.email])

        msg.html = render_template(
            "meals/shopping_list_email.html", shopping_list=shopping_list
        )
        mail.send(msg)

        flash("email sent, check your spam folder", category="info")
    else:
        flash("No ingredients in shopping list", category="danger")

    return redirect(url_for("meals.shopping_list"))
