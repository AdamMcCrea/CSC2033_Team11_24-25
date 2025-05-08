
from flask_login import current_user

from config import db, Meal


def meals_by_preference(preference):
    """queries all meals, orders meals by preference, and returns list of ordered meals"""

    meals = Meal.query.all()

    ordered_meals = []
    for meal in meals:
        if meal.preference == preference:
            ordered_meals.append(meal)

    for meal in meals:
        if meal not in ordered_meals:
            ordered_meals.append(meal)

    return ordered_meals



def generate_leftover_list():
    """generates and stores a leftover list for the user based on their meals, then also returns this"""
    leftover_list = []
    for meal in current_user.past_meals:
        ingredient_list = meal.ingredients.split(", ")

        for i in ingredient_list:
            if i not in leftover_list and not "":
                leftover_list.append(i)

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()

    return leftover_list

def generate_shopping_list():

    shopping_list = []
    for meal in current_user.current_meals:
        ingredients_list = meal.ingredients.split(", ")
        for i in ingredients_list:
            if i not in shopping_list and not "":
                shopping_list.append(i)

    current_user.shopping_list = ", ".join(shopping_list)
    db.session.commit()

    return shopping_list

def add_leftover_list():

    leftover_list = current_user.leftover_list.split(", ")
    for meal in current_user.past_meals:
        ingredients_list = meal.ingredients.split(", ")
        for i in ingredients_list:
            if i not in leftover_list and not "":
                leftover_list.append(i)

    current_user.leftover_list = ", ".join(leftover_list)
    db.session.commit()


def add_shopping_list():
    shopping_list = current_user.shopping_list.split(", ")
    for meal in current_user.current_meals:
        ingredients_list = meal.ingredients.split(", ")
        for i in ingredients_list:
            if i not in shopping_list and not "":
                shopping_list.append(i)

    current_user.shopping_list = ", ".join(shopping_list)
    db.session.commit()

def remove_shopping_list(meal):
    shopping_list = current_user.shopping_list.split(", ")
    ingredients_list = meal.ingredients.split(", ")

    for i in ingredients_list:
        if i in shopping_list:
            shopping_list.remove(i)


    for meal in current_user.current_meals:
        ingredients_list = meal.ingredients.split(", ")
        for i in ingredients_list:
            if i not in shopping_list and not "":
                shopping_list.append(i)

    current_user.shopping_list = ", ".join(shopping_list)
    db.session.commit()






