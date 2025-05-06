from flask_login import current_user

from config import db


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

