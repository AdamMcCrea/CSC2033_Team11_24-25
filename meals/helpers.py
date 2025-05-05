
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